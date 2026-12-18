"""Structural checks for the manually invoked factory-retro skill."""

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / ".github/skills/factory-retro/SKILL.md"
BUNDLED_SKILL = ROOT / "src/specfactory/assets/.github/skills/factory-retro/SKILL.md"


class FactoryRetroSkillTests(unittest.TestCase):
    def test_skill_is_manual_no_argument_and_defaults_to_current_session(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: factory-retro\n"))
        self.assertIn("disable-model-invocation: true", text)
        for phrase in (
            "manually invokes `/factory-retro`",
            "no arguments",
            "Review the current development session by default",
            "do not start a retrospective automatically",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_skill_covers_approved_development_activity_areas(self):
        text = SKILL.read_text(encoding="utf-8")
        for phrase in (
            "Factory Lead coordination",
            "specialist delegation, and handoffs",
            "instructions, context management",
            "exploration, and repeated work",
            "tool use and retries",
            "specification, planning, implementation, testing, code review",
            "approval gates",
            "workflow bottlenecks",
            "usage, duration, or cost only when directly supported",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_skill_limits_claims_to_available_evidence_and_supports_positive_observations(self):
        text = SKILL.read_text(encoding="utf-8")
        for phrase in (
            "Use only the current conversation and project evidence you can actually inspect",
            "Distinguish actions directly visible in the conversation from statements or records found in project artifacts",
            "do not assume access to earlier or hidden conversation history",
            "other agents' activity",
            "execution telemetry",
            "Do not invent actions, decisions, handoffs, causes, identity, timings, token counts, costs",
            "If evidence is insufficient, say so",
            "Include positive observations only when supported",
            "evidence limitations and their effect on the review",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_recorded_factory_analytics_are_labelled_evidence_and_other_telemetry_is_not_assumed(self):
        text = " ".join(SKILL.read_text(encoding="utf-8").split())
        for phrase in (
            "execution telemetry beyond the recorded Factory analytics files described below",
            "When present, recorded Factory analytics are project evidence you may read",
            "`specs/*/stories/*/execution-report.md`",
            "`execution-events.jsonl`",
            "`python scripts/factory_events.py summary`, which writes nothing",
            "Label what you take from them as recorded evidence, not observed in this conversation",
            "keep values they report as unknown unknown",
            "candidates to investigate, not confirmed waste",
            # retro behaviour is otherwise unchanged and it still creates no analytics
            "monitoring, analytics, or other background behavior",
            "The report is the only permitted repository change",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_report_is_standalone_and_identifies_its_scope_and_limitations(self):
        text = SKILL.read_text(encoding="utf-8").lower()
        for phrase in (
            "source project",
            "reviewed session or feature",
            "review scope",
            "evidence actually inspected",
            "executive summary",
            "prioritized findings",
            "positive observations",
            "handoff guidance",
            "evidence limitations",
            "without access to the source repository or session",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_each_finding_has_portable_evidence_and_distinguishes_claim_types(self):
        text = SKILL.read_text(encoding="utf-8").lower()
        for phrase in (
            "classification",
            "observed behavior",
            "evidence and provenance",
            "potential impact",
            "suspected cause",
            "hypothesis",
            "recommendation",
            "priority",
            "confidence",
            "verification",
            "inline, safely shareable evidence and context",
            "references are supplementary only",
            "redact sensitive details",
            "disclose material omissions",
            "narrow or omit any claim it cannot support",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_finding_scope_and_unsupported_fields_are_qualified(self):
        text = SKILL.read_text(encoding="utf-8").lower()
        for phrase in (
            "application-specific",
            "potential factory-wide",
            "do not generalize",
            "cause is unknown",
            "when evidence does not support",
            "do not force",
            "recommendation when evidence does not support one",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_report_preserves_positive_practices_and_quality_over_speed(self):
        text = SKILL.read_text(encoding="utf-8").lower()
        for phrase in (
            "positive observations only when supported",
            "quality",
            "reliability",
            "appropriate verification",
            "at the expense of software quality",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_recommendations_are_investigative_evidence_not_implementation_authority(self):
        text = SKILL.read_text(encoding="utf-8").lower()
        for phrase in (
            "evidence for factory lead evaluation",
            "investigation",
            "not authorization to implement",
            "do not implement recommendations",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_skill_preserves_read_only_scope_and_creates_a_new_markdown_report(self):
        text = SKILL.read_text(encoding="utf-8")
        for phrase in (
            "concise, standalone Markdown report",
            "choose a non-conflicting suffix",
            "Never overwrite an existing report",
            "The report is the only permitted repository change",
            "Do not implement recommendations",
            "modify these instructions",
            "monitoring, analytics, or other background behavior",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_skill_routes_single_feature_reports_to_an_existing_feature_folder(self):
        text = SKILL.read_text(encoding="utf-8")
        for phrase in (
            "exactly one clearly identified feature",
            "that feature folder already exists",
            "save it in that existing feature folder",
            "use `retrospective.md`",
            "numbered variant such as `retrospective-2.md`",
            "No date is required in a feature-local filename",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_skill_routes_multiple_unclear_or_unassociated_scope_to_fallback(self):
        text = SKILL.read_text(encoding="utf-8")
        for phrase in (
            "multiple features",
            "the scope is unclear",
            "work is unassociated with an existing feature folder",
            "save it under `docs/retrospectives/`",
            "Create that directory only as needed for this report",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_skill_uses_dated_fallback_names_and_never_overwrites_existing_reports(self):
        text = SKILL.read_text(encoding="utf-8")
        for phrase in (
            "For a report under `docs/retrospectives/`, use a dated Markdown filename",
            "If the proposed name is occupied",
            "choose a non-conflicting suffix",
            "verify the selected name is unused",
            "Existing dated filenames remain safe",
            "Never overwrite an existing report",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_source_and_bundled_skill_are_byte_for_byte_identical(self):
        self.assertEqual(SKILL.read_bytes(), BUNDLED_SKILL.read_bytes())

    def test_packaged_provider_skill_outputs_match_the_canonical_shared_sources(self):
        for name in (
            "factory-handoff", "factory-retro", "factory-session-handoff", "factory-ux-audit",
            "factory-ux-design", "factory-ux-guidelines", "factory-ux-review", "requirements-discovery",
        ):
            canonical = ROOT / "factory-source/shared/skills" / name / "SKILL.md"
            for output in (
                ROOT / "src/specfactory/assets/.github/skills" / name / "SKILL.md",
                ROOT / "src/specfactory/assets/.claude/skills" / name / "SKILL.md",
            ):
                with self.subTest(skill=name, output=output):
                    self.assertEqual(output.read_bytes(), canonical.read_bytes())


if __name__ == "__main__":
    unittest.main()
