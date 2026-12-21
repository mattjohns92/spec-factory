"""Structural checks for the manually invoked factory-retro skill."""

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / ".github/skills/factory-retro/SKILL.md"
BUNDLED_SKILL = ROOT / "src/specfactory/assets/.github/skills/factory-retro/SKILL.md"


class FactoryRetroSkillTests(unittest.TestCase):
    def _text(self):
        return " ".join(SKILL.read_text(encoding="utf-8").split())

    def assertPhrases(self, text, phrases):
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_skill_is_manual_read_only_and_needs_no_infrastructure(self):
        raw = SKILL.read_text(encoding="utf-8")
        self.assertTrue(raw.startswith("---\nname: factory-retro\n"))
        self.assertIn("disable-model-invocation: true", raw)
        description = raw.split("\n")[2]
        self.assertIn("Compare recorded Factory story executions", description)
        self.assertPhrases(self._text(), (
            "manually invokes `/factory-retro`",
            "do not start a retrospective automatically",
            "needs no database, dashboard, telemetry server, or transcript",
            "read-only except for one new report",
        ))

    def test_default_discovers_story_records_and_current_session(self):
        self.assertPhrases(self._text(), (
            "**No arguments** (the normal invocation; ask no follow-up questions)",
            "discover every `specs/*/stories/*/` record in the current repository, plus the current session",
            "states exactly which records and session evidence you read, and which you could not",
        ))

    def test_arguments_accept_records_and_external_repositories_are_read_only(self):
        self.assertPhrases(self._text(), (
            "story directories, event files, feature folders, or repository roots",
            "Expand a feature folder or repository root to its `specs/*/stories/*/` directories",
            "Records in other repositories are read only; nothing is written there",
            "that feature folder already exists in the current repository",
            "save it under `docs/retrospectives/` in the current repository",
        ))

    def test_commands_are_limited_to_read_only_summary(self):
        text = self._text()
        self.assertPhrases(text, (
            "`execution-report.md` and `execution-events.jsonl`",
            "`python scripts/factory_events.py summary <paths>`, which is read-only and prints to stdout",
            "Never run `report`, `summary --output`, `record`, `run`, or `hook`",
        ))
        for command in ("factory_events.py report", "factory_events.py record", "factory_events.py run",
                        "factory_events.py hook", "summary --output <"):
            with self.subTest(command=command):
                self.assertNotIn(command, text)

    def test_session_review_keeps_development_activity_areas(self):
        self.assertPhrases(self._text(), (
            "Factory Lead coordination, decisions, specialist delegation, and handoffs",
            "instructions, context management, exploration, and repeated work",
            "tool use and retries",
            "specification, planning, implementation, testing, code review, and approval gates",
            "workflow bottlenecks",
            "usage, duration, or cost only when directly supported",
        ))

    def test_comparison_quantifies_the_required_measures(self):
        self.assertPhrases(self._text(), (
            "Compare the stories",
            "Engineering, QA, review, and UX passes",
            "remediation cycles and their reasons",
            "check time by class, and full-suite and E2E frequency",
            "reruns on an unchanged tree and repeated failures",
            "delegation failures",
            "owner interventions and waiting",
        ))

    def test_recurrence_and_single_story_limit(self):
        self.assertPhrases(self._text(), (
            "recurring (seen in two or more stories) or one-off",
            "With a single story, say that recurrence cannot be assessed",
        ))

    def test_instrumentation_findings_are_separate_from_execution_inefficiencies(self):
        text = self._text()
        self.assertPhrases(text, (
            "**Instrumentation findings**",
            "**Execution inefficiencies**",
            "no check runs recorded despite reported test results",
            "an interrupted or unusually long interval counted as work",
            "the same command under different classes",
            "unknown event types",
            "Ignore unknown event types or fields and list them as limitations",
            "under **Instrumentation findings** and **Execution inefficiencies**",
        ))

    def test_blocking_assessment_is_labelled_inferred(self):
        self.assertPhrases(self._text(), (
            "whether each was blocking or optional",
            'label that assessment "inferred"',
        ))

    def test_report_answers_the_seven_questions(self):
        self.assertPhrases(self._text(), (
            "explicitly answers the seven questions",
            "What is slowing the Factory down?",
            "What is the evidence?",
            "Does it recur?",
            "Which part of the Factory should change?",
            "What specific change should be made?",
            "What improvement should we expect?",
            "How will we verify it?",
        ))

    def test_report_is_standalone_and_identifies_sources_staleness_and_limitations(self):
        text = self._text().lower()
        self.assertPhrases(text, (
            "source project",
            "review scope",
            "evidence actually inspected",
            "sources, and their staleness",
            "evidence limitations and their effect on the review",
            "executive summary",
            "story comparison",
            "prioritized findings",
            "handoff guidance",
            "without access to the source repository or session",
            "recorded evidence, not observed in this conversation",
            "distinguish actions directly visible in the conversation from statements or records found in project artifacts",
        ))

    def test_each_finding_has_required_fields_and_portable_evidence(self):
        text = self._text().lower()
        self.assertPhrases(text, (
            "**priority** and **confidence**",
            "**classification**",
            "recurring or one-off",
            "**observed behavior**",
            "**evidence and provenance**, with the source story",
            "**potential impact**",
            "**suspected cause**",
            "likely root cause as a hypothesis, with its uncertainty",
            "**recommendation**",
            "specific target agent, skill, policy, or tool file and the instruction or behavior to change",
            "generic advice is not acceptable",
            "**verification**",
            "measurable outcome",
            "inline, safely shareable evidence and context",
            "references are supplementary only",
            "redact sensitive details",
            "disclose material omissions",
            "narrow or omit any claim it cannot support",
        ))

    def test_recommendations_are_ranked(self):
        self.assertPhrases(self._text(), (
            "Ranked recommendations, ordered by expected impact, confidence, implementation cost, and regression risk",
        ))

    def test_existing_safeguards_are_kept(self):
        text = self._text().lower()
        self.assertPhrases(text, (
            "application-specific or potential factory-wide",
            "do not generalize an application-specific issue",
            "cause is unknown",
            "do not invent actions, decisions, handoffs, causes, identity, timings, token counts, costs",
            "values the records report as unknown stay unknown",
            "candidates to investigate, not confirmed waste",
            "if evidence is insufficient, say so",
            "do not force a finding, cause, metric, or recommendation when evidence does not support one",
            "positive observations only when supported",
            "check existing instructions or guardrails",
            "do not assume access to earlier or hidden conversation history",
            "other agents' activity",
            "execution telemetry beyond the recorded factory analytics files",
        ))

    def test_report_preserves_quality_over_speed(self):
        self.assertPhrases(self._text().lower(), (
            "at the expense of software quality, reliability, or appropriate verification",
        ))

    def test_recommendations_are_investigative_evidence_not_implementation_authority(self):
        self.assertPhrases(self._text().lower(), (
            "evidence for factory lead evaluation and investigation",
            "not authorization to implement",
            "do not implement recommendations",
        ))

    def test_skill_preserves_read_only_scope_and_creates_a_new_markdown_report(self):
        self.assertPhrases(self._text(), (
            "one concise, standalone Markdown report",
            "Never overwrite an existing report",
            "The report is the only permitted repository change",
            "change agent, skill, policy, application, or Factory files",
            "modify these instructions",
            "monitoring, analytics, or other background behavior",
        ))

    def test_skill_routes_single_feature_reports_to_an_existing_feature_folder(self):
        self.assertPhrases(self._text(), (
            "exactly one clearly identified feature",
            "that feature folder already exists",
            "save it in that existing feature folder",
            "Use `retrospective.md`",
            "numbered variant such as `retrospective-2.md`",
            "No date is required in a feature-local filename",
        ))

    def test_skill_routes_multiple_unclear_or_unassociated_scope_to_fallback(self):
        self.assertPhrases(self._text(), (
            "multiple features",
            "the scope is unclear",
            "work is unassociated with an existing feature folder",
            "save it under `docs/retrospectives/`",
            "Create that directory only as needed for this report",
        ))

    def test_skill_uses_dated_fallback_names_and_never_overwrites_existing_reports(self):
        self.assertPhrases(self._text(), (
            "For a report under `docs/retrospectives/`, use a dated Markdown filename",
            "If the proposed name is occupied",
            "choose a non-conflicting suffix",
            "verify the selected name is unused",
            "Existing dated filenames remain safe",
            "Never overwrite an existing report",
            "If you cannot create a new report safely, stop without modifying existing content",
        ))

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
