import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LEAD_PROFILE = Path(".github/agents/factory-lead.agent.md")
ARCHITECT_PROFILE = Path(".github/agents/architect.agent.md")
ENGINEER_PROFILE = Path(".github/agents/engineer.agent.md")
QA_PROFILE = Path(".github/agents/qa-engineer.agent.md")
REVIEWER_PROFILE = Path(".github/agents/code-reviewer.agent.md")
PACKAGED_ASSETS = Path("src/specfactory/assets")
COPILOT_PROFILES = (
    LEAD_PROFILE,
    ARCHITECT_PROFILE,
    ENGINEER_PROFILE,
    QA_PROFILE,
    REVIEWER_PROFILE,
)


class StoryDeliveryProfileTests(unittest.TestCase):
    """Check story delivery instructions and packaging, not live agent behavior."""

    def setUp(self):
        self.profile = (ROOT / LEAD_PROFILE).read_text(encoding="utf-8").lower()
        self.engineer_profile = (ROOT / ENGINEER_PROFILE).read_text(encoding="utf-8").lower()

    def assert_profile_includes(self, *phrases):
        self.assertEqual([phrase for phrase in phrases if phrase not in self.profile], [])

    def assert_engineer_profile_includes(self, *phrases):
        self.assertEqual(
            [phrase for phrase in phrases if phrase not in self.engineer_profile],
            [],
        )

    def assert_profile_rules(self, path, *patterns):
        profile = " ".join((ROOT / path).read_text(encoding="utf-8").lower().split())
        missing = [pattern for pattern in patterns if not re.search(pattern, profile)]
        self.assertFalse(missing, f"{path} missing rules: {', '.join(missing)}")

    def lead_paragraph(self, opening):
        paragraphs = (" ".join(text.split()) for text in re.split(r"\n[ \t]*\n", self.profile))
        matches = [paragraph for paragraph in paragraphs if paragraph.startswith(opening)]
        self.assertEqual(len(matches), 1, f"Expected one Lead paragraph beginning {opening!r}")
        return matches[0]

    def test_planning_prepares_guides_before_implementation(self):
        self.assert_profile_includes(
            "during planning",
            "ask the architect to draft",
            "for each approved story",
            "stories/us-nnn/quickstart.md",
            "verify each guide against the approved criteria before implementation",
        )

    def test_guide_contents_are_actionable_and_bounded(self):
        self.assert_profile_includes(
            "story identifier and objective",
            "prerequisites",
            "required data or configuration",
            "exercise steps",
            "expected results",
            "negative or edge checks",
            "later-story exclusions",
            "genuine dependencies and limitations",
        )

    def test_planning_discloses_limits_without_changing_approved_stories(self):
        self.assert_profile_includes(
            "practical impact on what can be verified",
            "do not claim independence",
            "ask the owner before changing approved behavior or reordering, splitting, or combining stories",
        )

    def test_root_guide_and_legacy_workflow_are_preserved(self):
        self.assert_profile_includes(
            "preserve the feature-root `quickstart.md`",
            "end-to-end guide for cross-story workflows and integration",
            "not a concatenation of story guides",
            "existing spec kit workflow without forced migration",
        )

    def test_engineer_handoff_is_bounded_to_the_current_story(self):
        self.assert_engineer_profile_includes(
            "current story identifier",
            "acceptance criteria",
            "applicable tasks",
            "applicable plan",
            "acceptance guide",
            "known constraints",
            "approved dependencies",
            "expected deliverables",
            "correction scope",
            "feature-level task list",
            "not an instruction to implement the entire feature",
        )

    def test_serious_risk_guidance_is_in_canonical_and_packaged_shared_policy(self):
        for path in (
            Path("factory-source/shared/factory-policy.md"),
            PACKAGED_ASSETS / ".github/instructions/software-factory.instructions.md",
            PACKAGED_ASSETS / ".claude/rules/software-factory.md",
        ):
            with self.subTest(profile=path.as_posix()):
                self.assert_profile_rules(
                    path,
                    r"report serious privacy, safety, financial-integrity, data-loss, security, "
                    r"or comparable risks prominently",
                    r"if continuing may be unsafe, pause and escalate to factory lead",
                    r"escalation does not authorize unrelated changes",
                )

    def test_lead_derives_and_communicates_scope_from_existing_artifacts(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"derive the authorized work boundary from applicable existing owner requests, "
            r"spec kit artifacts, story criteria, bug artifacts, and workflow evidence",
            r"communicate the intended outcome, approved criteria, relevant dependencies and "
            r"integration areas, and explicit exclusions or deferrals",
            r"do not require a separate mandatory scope document",
        )

    def test_lead_uses_one_scope_decision_procedure_across_five_workflows(self):
        lead = " ".join((ROOT / LEAD_PROFILE).read_text(encoding="utf-8").lower().split())
        procedure = re.search(
            r"use the same scope-and-approval procedure for ([^.]+)\.",
            lead,
        )
        self.assertIsNotNone(procedure, "Lead must define one shared scope procedure")
        for context in (
            "feature development",
            "story implementation",
            "bug fixing",
            "qa remediation",
            "code review",
        ):
            with self.subTest(context=context):
                self.assertIn(context, procedure[1])
        steps = (
            "first ground",
            "then identify its evidence, acceptance impact",
            "assess the minimum necessary remedy",
            "finally authorize and coordinate",
        )
        positions = [lead.index(step) for step in steps]
        self.assertEqual(positions, sorted(positions), "Lead decision procedure must be ordered")

    def test_lead_authorizes_routine_fixes_and_localized_blockers_without_owner_gate(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"ordinary corrections needed to meet approved criteria",
            r"necessary localized blockers",
            r"without additional owner approval",
            r"within existing authority",
            r"minimum necessary remedy",
        )

    def test_lead_retains_owner_gates_and_resolves_conflicts_within_authority(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"consequential",
            r"destructive",
            r"materially ambiguous",
            r"materially out.of.scope",
            r"pause[^.]*owner(?:'s)? decision",
            r"conflicting scope or approval guidance",
            r"resolve conflicting scope or approval guidance[^.]*"
            r"routine in.scope decisions within existing authority",
        )

    def test_scope_autonomy_preserves_feature_012_story_checkpoints(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"scope autonomy does not waive feature 012 checkpoints",
            r"owner's explicit authorization requirement for automatic story continuation",
        )

    def test_qa_and_reviewer_report_evidence_and_impact_without_authorizing_repairs(self):
        for path in (QA_PROFILE, REVIEWER_PROFILE):
            with self.subTest(profile=path.name):
                self.assert_profile_rules(
                    path,
                    r"report[^.]*evidence",
                    r"acceptance impact",
                    r"origin confidence",
                    r"to factory lead",
                    r"do not authorize (?:or assign )?repair",
                    r"factory lead determines disposition",
                )

    def test_lead_distinguishes_feature_019_categories_and_decides_from_evidence(self):
        lead = " ".join((ROOT / LEAD_PROFILE).read_text(encoding="utf-8").lower().split())
        categories = (
            "in-scope defect",
            "necessary blocking dependency",
            "unrelated pre-existing defect",
            "optional improvement",
            "critical risk",
        )
        for category in categories:
            with self.subTest(category=category):
                self.assertIn(category, lead)
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"supporting evidence[^.]*acceptance impact[^.]*origin confidence"
            r"[^.]*feature 019[^.]*triage category",
            r"(?:determine|assess)[^.]*whether[^.]*directly blocks? implementation"
            r" or meaningful verification",
            r"(?:unclear[^.]*blocking status|blocking status[^.]*unclear)"
            r"[^.]*report[^.]*uncertainty",
            r"missing or inconclusive baseline evidence[^.]*not[^.]*proof"
            r"[^.]*introduced or pre.existing",
            r"critical risk[^.]*does not[^.]*authorize[^.]*broader remediation",
        )
        triage = self.lead_paragraph("for each finding, keep supporting evidence")
        positions = [
            triage.index("supporting evidence"),
            triage.index("acceptance impact"),
            triage.index("origin confidence"),
            triage.index("feature 019"),
        ]
        self.assertEqual(positions, sorted(positions))

    def test_lead_feature_012_story_classification_is_separate_from_action_category(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"feature 019[^.]*triage category[^.]*separate from"
            r"[^.]*feature 012[^.]*origin(?:/| and )story.relationship",
            r"neither[^.]*classification[^.]*inferred from the other",
        )

    def test_engineer_acts_on_lead_authorized_acceptance_fixes_and_direct_blockers_only(self):
        self.assert_profile_rules(
            ENGINEER_PROFILE,
            r"lead.authorized[^.]*corrections needed to meet approved criteria",
            r"directly blocking implementation or meaningful verification",
            r"minimum remedy[^.]*routine[^.]*localized[^.]*in.scope"
            r"[^.]*without an additional owner approval",
            r"do not independently authorize[^.]*unassigned",
            r"unrelated[^.]*uncertain.origin[^.]*optional improvements",
        )

    def test_qa_and_reviewer_keep_finding_dimensions_and_feature_012_separate(self):
        categories = (
            "in-scope defect",
            "necessary blocking dependency",
            "unrelated pre-existing defect",
            "optional improvement",
            "critical risk",
        )
        for path in (QA_PROFILE, REVIEWER_PROFILE):
            with self.subTest(profile=path.name):
                self.assert_profile_rules(
                    path,
                    r"supporting evidence",
                    r"acceptance impact",
                    r"origin confidence",
                    r"feature 019[^.]*triage category",
                    r"feature 012[^.]*origin[^.]*story.relationship",
                    r"directly blocks? implementation or meaningful verification",
                    r"(?:unclear[^.]*blocking status|blocking status[^.]*unclear)",
                    r"limitations",
                    r"factory lead",
                )
                profile = " ".join((ROOT / path).read_text(encoding="utf-8").lower().split())
                for category in categories:
                    with self.subTest(profile=path.name, category=category):
                        self.assertIn(category, profile)
                self.assert_profile_rules(
                    path,
                    r"feature 019[^.]*category[^.]*separate from"
                    r"[^.]*feature 012[^.]*classification",
                    r"do not infer[^.]*origin[^.]*impact",
                    r"uncertain origin[^.]*baseline evidence[^.]*missing or inconclusive",
                )

    def test_engineer_executes_authorized_routine_corrections_without_new_owner_gate(self):
        self.assert_profile_rules(
            ENGINEER_PROFILE,
            r"lead.authorized routine in.scope corrections",
            r"necessary localized blockers",
            r"without an additional owner approval",
            r"return material[^.]*unassigned work to factory lead",
        )

    def test_architect_grounds_advice_in_approved_scope_and_returns_concerns(self):
        self.assert_profile_rules(
            ARCHITECT_PROFILE,
            r"approved requirements",
            r"material feasibility or scope concerns",
            r"return control to factory lead",
            r"do not implement code, change requirements, create a parallel task tracker, "
            r"approve a specification or plan, or authorize scope expansion",
        )

    def test_engineer_refers_unassigned_findings_to_factory_lead(self):
        self.assert_profile_rules(
            ENGINEER_PROFILE,
            r"when assessing findings, act only on assigned work\. stop and refer material "
            r"scope changes or unassigned unrelated repairs to factory lead",
        )

    def test_engineer_includes_only_minimum_necessary_foundation(self):
        self.assert_engineer_profile_includes(
            "minimum foundational work",
            "necessary for the current story or an approved dependency",
            "does not authorize later-story or unrelated functionality",
        )

    def test_factory_lead_assesses_the_story_before_starting(self):
        self.assert_profile_includes(
            "before starting each story, assess",
            "approved acceptance criteria",
            "applicable tasks and dependencies",
            "story guide",
            "likely change areas",
            "relative size",
            "material risks",
            "preceding-story checkpoint",
            "resolve missing context from repository evidence; pause and ask only when the "
            "missing item is an owner decision or a genuine blocker",
        )

    def test_factory_lead_reassesses_material_deviation_before_proceeding(self):
        self.assert_profile_includes(
            "material deviation",
            "substantial unrelated refactor",
            "new infrastructure",
            "new behavior",
            "repeated regressions",
            "necessity",
            "simpler alternatives",
            "deferral",
            "owner authorization",
            "before proceeding with material out-of-scope work",
        )

    def test_factory_lead_uses_size_as_a_signal_not_a_fixed_limit(self):
        self.assert_profile_includes(
            "size is treated as a signal for reassessment",
            "not an arbitrary file, line, or commit limit",
        )

    def test_feature_quickstarts_do_not_require_an_external_fixture(self):
        self.assertNotIn("`specfactory_test_project`", self.profile)
        self.assertNotIn("distinct disposable copy", self.profile)

    def test_quickstart_checkpoint_records_observed_evidence(self):
        self.assert_profile_includes(
            "actual command or action",
            "actual output or observed result",
            "exit status when applicable",
            "actual changed paths",
            "unavailable task, model, or runtime metadata as unknown",
            "only report live native dispatch when the assignment and result were observed",
        )

    def test_readiness_requires_complete_evidence_and_passing_quality_gates(self):
        self.assert_profile_includes(
            "`ready for owner decision` only when",
            "required quickstart outcomes and evidence are complete",
            "qa and review pass",
            "no blocking finding remains",
            "`not ready`",
            "`blocked`",
        )

    def test_quickstart_readiness_does_not_authorize_progression(self):
        self.assert_profile_includes(
            "neither passing tests nor readiness counts as acceptance",
            "do not start the next story on that basis",
        )

    def test_story_summary_records_what_was_approved_delivered_and_verified(self):
        summaries = [
            " ".join(paragraph.split())
            for paragraph in self.profile.split("\n\n")
            if "stories/us-nnn/summary.md" in paragraph
        ]
        fields = {
            "checkpoint record": r"(?:record|write|save)\b[^.]*stories/us-nnn/summary\.md",
            "approved behavior": r"approved behavior",
            "actual changes": r"actual (?:changes|implementation)",
            "approximate change size": r"approximate (?:change )?size",
            "generated files where practical": r"distinguish\w*[^.]*generated files[^.]*"
            r"(?:where|when) practical",
            "automated and manual checks actually run": r"actual automated and manual checks"
            r"|automated and manual checks (?:actually )?(?:run|performed)",
            "QA and review outcomes": r"qa and (?:code )?review (?:outcomes|results|verdicts)",
            "known-issue IDs": r"known[- ]issue (?:ids|identifiers)",
            "outstanding work": r"outstanding work",
            "limitations": r"limitations",
            "status": r"\bstatus\b",
        }
        missing = [
            field for field, pattern in fields.items()
            if not any(re.search(pattern, summary) for summary in summaries)
        ]
        self.assertFalse(missing, f"stories/us-NNN/summary.md missing fields: {', '.join(missing)}")

    def test_factory_lead_requires_owner_acceptance_before_next_story_by_default(self):
        paragraph = self.lead_paragraph("by default, present the checkpoint")
        self.assertTrue(
            paragraph.startswith(
                "by default, present the checkpoint and wait for explicit owner "
                "acceptance before starting the next story."
            ),
            paragraph,
        )
        self.assertIn(
            "if the selection cannot be reliably observed for the current feature run, "
            "report that limitation and use the default pause.",
            paragraph,
        )

    def test_automatic_continuation_requires_explicit_run_local_selection_and_clean_checkpoint(self):
        paragraph = self.lead_paragraph("automatic continuation is allowed only")
        self.assertTrue(
            paragraph.startswith(
                "automatic continuation is allowed only if the owner explicitly selects it "
                "for the current feature run, the checkpoint is ready under the rules above, "
                "qa and code review both pass, and no unresolved blocking findings remain."
            ),
            paragraph,
        )
        self.assertIn(
            "write and present the checkpoint before continuing to the next story "
            "without another routine approval.",
            paragraph,
        )
        self.assertIn(
            "feature or story approval does not select automatic continuation; neither does "
            "an instruction to implement a story, a selection in another run, or silence.",
            paragraph,
        )
        self.assertIn(
            "do not persist the selection as a preference or configuration, "
            "or carry the mode across feature runs.",
            paragraph,
        )

    def test_incomplete_or_blocked_checkpoint_is_not_accepted_and_cannot_auto_advance(self):
        paragraph = self.lead_paragraph("report `ready for owner decision` only when")
        self.assertIn(
            "if a required check fails or blocking findings remain unresolved, or required "
            "evidence, qa, or review is otherwise incomplete, blocked, failed, or partial, "
            "report actual status: `not ready` for failures or unresolved blockers, or "
            "`blocked` or `incomplete` when evidence or prerequisites prevent meaningful "
            "verification.",
            paragraph,
        )
        self.assertIn(
            "give the reason, do not claim full verification or report the story as accepted, "
            "and do not advance automatically.",
            paragraph,
        )

    def test_factory_lead_gives_concise_updates_at_meaningful_points(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"concise (?:progress )?updates"
            r"(?=[^.]*milestones?)(?=[^.]*material findings?)"
            r"(?=[^.]*decisions?)(?=[^.]*checkpoints?)",
            r"(?:without|rather than|not|never)[^.]*(?:tool-by-tool|every tool call|each tool call)",
        )

    def test_qa_and_reviewer_classify_finding_origin_and_story_impact(self):
        for path in (QA_PROFILE, REVIEWER_PROFILE):
            with self.subTest(profile=path.name):
                self.assert_profile_rules(
                    path,
                    r"classif\w*[^.]*findings|findings[^.]*classif\w*",
                    r"introduced regressions?",
                    r"story[- ]blocking (?:pre[- ]existing|existing) defects?",
                    r"unrelated pre[- ]existing defects?",
                    r"uncertain[- ]origins?",
                    r"optional improvements?|technical debt",
                    r"proportionate[^.]*baseline|baseline[^.]*proportionate",
                    r"(?:preserve|retain|report) (?:the )?uncertainty",
                    r"(?:do not|never)[^.]*label[^.]*regression[^.]*(?:without|unless)",
                )

    def test_qa_defines_introduced_regression_as_previously_working_behavior_broken(self):
        for path in (QA_PROFILE, PACKAGED_ASSETS / QA_PROFILE):
            with self.subTest(profile=str(path)):
                profile = " ".join((ROOT / path).read_text(encoding="utf-8").split())
                self.assertIn(
                    "- Introduced regression: evidence shows previously working behavior that the "
                    "current story broke.",
                    profile,
                )
                self.assertNotIn("the current story introduced the defect", profile)
        for path in (REVIEWER_PROFILE, PACKAGED_ASSETS / REVIEWER_PROFILE):
            with self.subTest(profile=str(path)):
                profile = " ".join((ROOT / path).read_text(encoding="utf-8").split())
                self.assertIn("introduced regressions (previously working behavior the story broke)", profile)

    def test_qa_runs_story_checks_and_reports_only_observed_evidence(self):
        self.assert_profile_rules(
            QA_PROFILE,
            r"acceptance criteria",
            r"(?:story|story-specific) (?:quickstart|guide)",
            r"negative (?:checks|cases|behavior)",
            r"regression checks",
            r"exact commands or (?:procedures|actions)",
            r"actual (?:outcomes|results)",
            r"limitations",
            r"do not (?:claim|report)[^.]*checks?[^.]*(?:not run|not perform)",
            r"do not (?:edit|write)[^.]*\b(?:implementation|source)\b[^.]*tests",
        )

    def test_reviewer_independently_inspects_story_diff_and_qa_evidence(self):
        self.assert_profile_rules(
            REVIEWER_PROFILE,
            r"independently (?:review|inspect)|independent review",
            r"actual (?:story )?diff",
            r"(?:story|approved) (?:requirements|acceptance criteria)",
            r"qa (?:test )?evidence",
            r"correctness",
            r"regressions",
            r"security",
            r"reliability",
            r"scope (?:expansion|creep)",
            r"compatibility with (?:relevant )?existing behavior",
        )

    def test_lead_assigns_independent_story_qa_and_review(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"(?:independent[^.]*\bqa\b|\bqa\b[^.]*independent)",
            r"(?:independent[^.]*\breview\b|\breview\b[^.]*independent)",
        )

    def test_lead_coordinates_bounded_correction_and_reverification(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"(?:correct|fix)\w*[^.]*introduced regressions?[^.]*before (?:story )?acceptance"
            r"|introduced regressions?[^.]*(?:correct|fix)\w*[^.]*before (?:story )?acceptance",
            r"(?:repeat|rerun)[^.]*affected[^.]*(?:qa|checks)[^.]*review",
            r"story[- ]blocking (?:pre[- ]existing|existing) defects?",
            r"proportionate[^.]*in[- ]scope|in[- ]scope[^.]*proportionate",
            r"owner authorization[^.]*scope expansion|scope expansion[^.]*owner",
            r"(?:record|report)[^.]*unrelated[^.]*findings|unrelated[^.]*findings[^.]*record",
        )

    def test_engineer_does_not_treat_findings_as_repair_authority(self):
        self.assert_profile_rules(
            ENGINEER_PROFILE,
            r"(?:correct|fix)[^.]*introduced regressions?",
            r"(?:correct|fix)[^.]*existing story blockers? only (?:when|if) "
            r"lead approves[^.]*proportionate[^.]*in[- ]scope fix",
            r"(?:pause|stop)[^.]*material[^.]*scope",
            r"(?:do not (?:repair|fix|include)|does not authorize)[^.]*unrelated[^.]*defects?",
            r"(?:do not (?:repair|fix|include)|does not authorize)[^.]*uncertain",
            r"(?:do not (?:repair|fix|include)|does not authorize)[^.]*optional",
        )

    def test_lead_escalates_serious_risks_without_authorizing_unrelated_changes(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"serious[^.]*security",
            r"financial[- ]correctness",
            r"data[- ]loss",
            r"(?:escalat\w*|report)[^.]*\bserious\b[^.]*\brisks? to (?:the )?owner\b",
            r"(?:pause|stop|do not proceed)[^.]*(?:safe|risk)",
            r"(?:do not|does not)[^.]*authoriz\w*[^.]*unrelated (?:changes|repairs|work)",
        )

    def test_lead_reassesses_repeated_design_corrections_without_a_hard_cap(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"(?:about|approximately|roughly) (?:two|2) substantial correction"
            r"[^.]*same (?:underlying )?design problem",
            r"\breassess\w*[^.]*approach",
            r"not a (?:hard|fixed) (?:limit|cap)",
        )

    def test_lead_routes_bounded_acceptance_and_verification_corrections(self):
        correction = self.lead_paragraph(
            "for a correction required by approved criteria or a direct blocker to implementation "
            "or meaningful verification"
        )
        for requirement in (
            "same scope-and-approval procedure",
            "approved requirements",
            "relevant evidence",
            "bounded correction objective",
            "without additional owner approval",
            "within existing authority",
            "qa or code review finding",
            "meaningful verification",
            "unrelated findings",
            "disclosed and deferred",
            "not automatically assigned",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, correction)

    def test_lead_repeats_affected_checks_and_reviews_the_final_change(self):
        follow_up = self.lead_paragraph("after correction edits")
        for requirement in (
            "qa engineer repeat affected checks",
            "code reviewer perform a focused re-review of the relevant final change",
            "before completion is reported",
            "repeat broader qa or review only when the change or its risk justifies it",
            "three cycles per failure category",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, follow_up)

    def test_lead_reports_incomplete_verification_and_unrelated_failures_honestly(self):
        status = self.lead_paragraph("when reporting story completion")
        for requirement in (
            "missing required checks",
            "independent review, handoff, permission, capability, or evidence",
            "explicitly report the limitation",
            "do not report the work as fully verified",
            "unrelated failure",
            "they do not automatically block delivery",
            "prevents meaningful confirmation",
            "do not report the work as successfully verified",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, status)

    def test_lead_preserves_existing_retry_reassessment_and_checkpoint_rules(self):
        lead = " ".join((ROOT / LEAD_PROFILE).read_text(encoding="utf-8").lower().split())
        for requirement in (
            "existing limit of three automatic cycles per failure category",
            "fresh unique slug for each retry",
            "preserve prior reports",
            "not a hard cap on legitimate corrections",
            "scope autonomy does not waive feature 012 checkpoints",
            "owner's explicit authorization requirement for automatic story continuation",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, lead)

    def test_lead_prefers_existing_issue_mechanism_and_only_falls_back_when_absent(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"use a suitable existing project[- ]level issue mechanism when available; "
            r"use the affected repository's established `docs/known-issues\.md` fallback "
            r"only when no suitable existing project[- ]level issue mechanism is available",
            r"(?:do not|never|must not)[^.]*create[^.]*"
            r"(?:feature[- ]local registry|registry[^.]*feature (?:specification )?director)",
        )

    def test_lead_preserves_unrelated_issue_evidence_and_exclusion_rationale(self):
        record = self.lead_paragraph("record relevant unrelated pre-existing findings")
        for requirement in (
            r"observed issue",
            r"supporting evidence",
            r"why[^.;]*excluded from current work",
            r"origin confidence",
            r"(?:likely )?(?:impact or priority)[^.;]*reasonably assessable",
        ):
            with self.subTest(requirement=requirement):
                self.assertRegex(record, requirement)

    def test_lead_reports_unavailable_existing_issue_mechanisms_without_creating_a_system(self):
        self.assert_profile_rules(
            LEAD_PROFILE,
            r"suitable existing project[- ]level (?:issue mechanism|known-issues registry)",
            r"affected repository's established `docs/known-issues\.md` fallback only "
            r"when no suitable existing project[- ]level issue mechanism is available",
            r"if neither[^.]*suitable existing issue mechanism[^.]*fallback[^.]*"
            r"can be used[^.]*report the limitation",
            r"do not silently introduc[^.]*platform[^.]*database[^.]*permanent agent"
            r"[^.]*separate workflow[^.]*parallel tracker",
            r"recording (?:a )?(?:finding|issue)[^.]*"
            r"(?:neither[^.]*blocker[^.]*nor[^.]*authoriz|"
            r"does not[^.]*blocker[^.]*does not[^.]*authoriz)[^.]*repair",
            r"ids? only[^.]*story[^.]*qa[^.]*review[^.]*summary[^.]*artifacts[^.]*"
            r"(?:rather than|without)[^.]*?(?:duplicat|cop(?:y|ying|ies))[^.]*records?",
        )

    def test_lead_requires_initial_known_issue_fields_and_repository_identity(self):
        record = self.lead_paragraph("record relevant unrelated pre-existing findings")
        for field in (
            r"stable (?:id|identifier)\b", r"\bdescription\b", r"\bseverity\b",
            r"affected area", r"supporting evidence", r"origin confidence",
            r"originating story", r"initial `?open`? status|status[^.;]*initial[^.;]*\bopen\b",
            r"affected repository[^.;]*multi[- ]repository|multi[- ]repository[^.;]*affected repository",
        ):
            self.assertRegex(record, field)

    def test_lead_uses_id_only_artifact_references_without_adding_blockers_or_repairs(self):
        record = self.lead_paragraph("record relevant unrelated pre-existing findings")
        self.assertRegex(
            record,
            r"(?=[^.]*\bstory\b)(?=[^.]*\bqa\b)(?=[^.]*\breview\b)(?=[^.]*\bsummary\b)"
            r"(?=[^.]*\b(?:id|identifier)s?\b)(?=[^.]*(?:rather than|without) duplicat)"
            r"[^.]*\bartifacts\b",
        )
        self.assertRegex(
            record,
            r"recording (?:an? |the )?(?:issue|finding)[^.]*(?:neither|does not|never)"
            r"[^.]*\bblock(?:er|ing)?\b[^.]*"
            r"(?:grants? repair authority|authoriz\w*[^.]*(?:repair|fix))",
        )

    def test_qa_and_reviewer_reference_recorded_issues_by_id_without_repair_authority(self):
        for path in (QA_PROFILE, REVIEWER_PROFILE):
            with self.subTest(profile=path.name):
                paragraphs = re.split(r"\n[ \t]*\n", (ROOT / path).read_text(encoding="utf-8").lower())
                rules = {
                    "story artifact references known-issue IDs": r"(?=[^.]*\bstory\b)"
                    r"(?=[^.]*\b(?:artifacts?|reports?|qa\.md|review\.md)\b)"
                    r"[^.]*\b(?:known[- ]issue ids?|known[- ]issue identifiers?"
                    r"|(?:known[- ]|recorded )issues? by (?:id|identifier))\b",
                    "no copied full issue record": r"(?:do not|never|rather than|without)"
                    r"[^.]*\b(?:copy|reproduc|duplicat)\w*[^.]*\brecords?\b",
                    "no repair authority from recording or referencing an issue":
                    r"(?:record\w*|referenc\w*)[^.]*(?:does not|must not|never|nor)"
                    r"[^.]*(?:authoriz\w*[^.]*(?:repairs?|fix)|grants? repair authority)"
                    r"|(?:do not|never) authoriz\w*[^.]*(?:repairs?|fix)[^.]*(?:record|referenc)",
                }
                issue_rules = " ".join(
                    " ".join(paragraph.split()) for paragraph in paragraphs
                    if re.search(r"known[- ]issues?|recorded issues?", paragraph)
                )
                missing = [rule for rule, pattern in rules.items() if not re.search(pattern, issue_rules)]
                self.assertFalse(missing, f"{path.name} missing: {', '.join(missing)}")

    def test_lead_explicitly_excludes_advanced_known_issue_workflows(self):
        exclusions = {
            "Requirements Discovery surfacing": r"(?:requirements )?discovery\b",
            "planning surfacing": r"\bplanning\b",
            "cross-feature discovery": r"\bcross[- ]feature\b[^.!?]*\b(?:discover|search)\w*",
            "advanced deduplication": r"\badvanced (?:deduplication|duplicate (?:detection|matching))",
            "lifecycle management": r"\blifecycle (?:management|transitions?)",
            "automatic resolution": r"\b(?:automatic\w* (?:resolution|resolv\w*)|auto[- ]resolv\w*)",
            "automatic closure": r"(?:automatic\w*|auto[- ])[^.!?]*\bclos(?:e|ing|ure)\b|auto[- ]clos\w*",
            "Bug Fixing ID integration": r"(?=[^.!?]*bug fixing)(?=[^.!?]*\b(?:ids?|identifiers?)\b)"
            r"[^.!?]*\bintegrat\w*",
            "resolved history": r"\bresolved(?:[- ]issues?)?[- ]history\b",
            "issue-management reporting": r"\b(?:resolved[- ]issue|issue[- ]management)[^.!?]*\breporting\b",
            "automatic addition to new specs": r"(?=[^.!?]*\bauto(?:matic\w*|[- ]))"
            r"(?=[^.!?]*\bnew spec(?:ification)?s\b)[^.!?]*\b(?:add|includ|inclus)\w*",
        }
        exclusions_text = re.findall(
            r"\b(?:do not|must not|never|no|excludes?|does not include|out of scope)\b[^.!?]*",
            " ".join(self.profile.split()),
        )
        issue_surfacing = r"\b(?:search|surfac|discover)\w*[^.!?]*known[- ]issues?[^.!?]*"
        for label in ("Requirements Discovery surfacing", "planning surfacing"):
            exclusions[label] = issue_surfacing + exclusions[label]
        missing = [
            label for label, pattern in exclusions.items()
            if not any(re.search(pattern, rule) for rule in exclusions_text)
        ]
        self.assertFalse(missing, f"Lead missing known-issue exclusions: {', '.join(missing)}")

    def test_reviewer_explicitly_preserves_feature_012_known_issue_exclusions(self):
        profile = " ".join((ROOT / REVIEWER_PROFILE).read_text(encoding="utf-8").lower().split())
        scope = re.search(r"for feature 012 story reviews, treat the following as out of scope: ([^.]+)", profile)
        exclusions = (
            "known-issue discovery or surfacing in requirements discovery or planning",
            "automated cross-feature issue discovery",
            "advanced duplicate detection",
            "issue lifecycle management",
            "automatic issue resolution or closure",
            "bug fixing integration through issue ids",
            "resolved-issue history or issue-management reporting",
            "automatic inclusion of known issues in new specifications",
        )
        missing = [exclusion for exclusion in exclusions if not scope or exclusion not in scope[1]]
        self.assertFalse(missing, f"Code Reviewer missing Feature 012 exclusions: {', '.join(missing)}")

    def test_lead_continues_authorized_story_work_and_can_report_readiness_with_limitations(self):
        continuation = (
            "own delivery of the active story",
            "until the story is ready for owner acceptance or a valid stopping point applies",
            "valid stopping points are: the active story is ready for owner acceptance; "
            "a consequential decision requires owner approval; a genuine technical blocker "
            "prevents meaningful progress; a permission, security, or execution boundary "
            "prevents continuation; or an actual runtime execution limit, in which case leave "
            "a clear resumable checkpoint.",
            "completing a task, specialist handoff, documentation update, or intermediate check "
            "is not a stopping point",
            "do not ask the owner to confirm or continue work that is already authorized",
            "state the decision needed, why it cannot safely be made autonomously, the options, "
            "your recommendation with reasons, and what work is blocked",
        )
        never_a_limitation = (
            "a failing required check, an unresolved blocking finding, or a missing required "
            "check, qa verdict, code review verdict, or ux verdict (where ux applies and ux designer "
            "is installed) is never a limitation; report it as "
        )
        readiness = {
            Path(".github/agents/factory-lead.agent.md"): (
                "`ready for owner decision \u2014 with limitations`",
                never_a_limitation + "`not ready`, `blocked`, or `incomplete`.",
            ),
            Path(".claude/agents/factory-lead.md"): (
                "present it as ready with limitations",
                never_a_limitation + "not ready, blocked, or incomplete.",
            ),
        }
        for path, (ready_with_limitations, not_a_limitation) in readiness.items():
            for root in (ROOT, ROOT / PACKAGED_ASSETS):
                with self.subTest(profile=str(root / path)):
                    profile = " ".join((root / path).read_text(encoding="utf-8").lower().split())
                    for phrase in (
                        *continuation,
                        ready_with_limitations,
                        "list each unverified behavior",
                        "low- or medium-risk work",
                        not_a_limitation,
                    ):
                        self.assertIn(phrase, profile)

        packaged_copilot_lead = " ".join(
            (ROOT / PACKAGED_ASSETS / ".github/agents/factory-lead.agent.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn(
            "For an actionable QA or Code Review finding, provide Engineer with the approved "
            "requirements, relevant evidence, and a bounded correction objective; do not assign "
            "unrelated findings.",
            packaged_copilot_lead,
        )

    def test_lead_engineer_and_handoff_support_continuous_story_refinement(self):
        handoff = Path("skills/factory-handoff/SKILL.md")
        expected = {
            "lead": (
                (Path(".github/agents/factory-lead.agent.md"), Path(".claude/agents/factory-lead.md")),
                (
                    "refine the active story before acceptance without creating a new feature",
                    "actual and cumulative impact",
                    "do not ask the owner to classify it",
                    "amend that story's existing spec kit artifacts in place",
                    "normal new-feature process for substantial independent functionality",
                    "adjustment requested after acceptance as new work",
                    "consistent with the story's intent",
                    "pause when it is materially ambiguous, conflicts with other approved requirements, "
                    "changes the approved plan's approach",
                    "raises the story's risk tier",
                    "draws in another story's scope",
                    "requires a new consequential risk, cost, permission, or action",
                    "meets another material-change or stopping condition",
                    "acceptance given together with a requested change as a refinement before acceptance",
                    "ready for owner acceptance or a valid stopping point applies",
                ),
            ),
            "engineer": (
                (Path(".github/agents/engineer.agent.md"), Path(".claude/agents/engineer.md")),
                (
                    "for an assigned story refinement, implement only the described adjustment",
                    "update directly affected tests and any story artifacts named in the assignment",
                ),
            ),
            "handoff": (
                (Path(".github") / handoff, Path(".claude") / handoff),
                ("for a story refinement requested before acceptance",),
            ),
        }
        for paths, phrases in expected.values():
            files = [root / path for path in paths for root in (ROOT, ROOT / PACKAGED_ASSETS)]
            if paths[0].name == "SKILL.md":
                files.append(ROOT / "factory-source/shared" / handoff)
            for file in files:
                with self.subTest(profile=str(file)):
                    text = " ".join(file.read_text(encoding="utf-8").lower().split())
                    self.assertEqual([phrase for phrase in phrases if phrase not in text], [])
                    if paths == expected["lead"][0]:
                        self.assertNotIn("pause only when", text)

    def test_packaged_copilot_adapters_inherit_shared_instructions(self):
        duplicated_clauses = (
            "Implement only the assigned current story and its approved tasks.",
            "The owner is the final authority for project scope and acceptance.",
            "Never treat silence as owner acceptance",
        )
        for path in COPILOT_PROFILES:
            with self.subTest(profile=path.name):
                profile = (ROOT / PACKAGED_ASSETS / path).read_text(encoding="utf-8")
                self.assertIn("include-custom-instructions: true", profile)
                self.assertIn(
                    "Follow the shared Factory policy inherited through project instructions.",
                    profile,
                )
                for clause in duplicated_clauses:
                    self.assertNotIn(clause, profile)


SHARED_POLICY = Path("factory-source/shared/factory-policy.md")
POLICY_OUTPUTS = (
    Path(".claude/rules/software-factory.md"),
    Path(".github/instructions/software-factory.instructions.md"),
)
STAGED_ROLES = {
    "engineer": (Path(".claude/agents/engineer.md"), ENGINEER_PROFILE),
    "lead": (Path(".claude/agents/factory-lead.md"), LEAD_PROFILE),
    "qa": (Path(".claude/agents/qa-engineer.md"), QA_PROFILE),
}


def normalized(path):
    return " ".join(path.read_text(encoding="utf-8").lower().split())


def role_copies(role):
    return [root / path for path in STAGED_ROLES[role] for root in (ROOT, ROOT / PACKAGED_ASSETS)]


def policy_copies():
    copies = [ROOT / SHARED_POLICY]
    for path in POLICY_OUTPUTS:
        copies += [ROOT / path, ROOT / PACKAGED_ASSETS / path]
    return copies


class StagedVerificationProfileTests(unittest.TestCase):
    """Feature 026 US-001: staged, risk-based verification wording (FR-001 to FR-006)."""

    STAGES = (
        "run focused checks for the changed code while implementing",
        "run story verification once when the coherent story is complete, against the delivered "
        "tree",
        "during remediation, run affected checks and regression coverage, with broader suites only "
        "when the change, an earlier failure, or the risk justifies them",
    )
    PROJECT_RULES_PREVAIL = "stronger constitution or project testing rules prevail"
    HIGH_RISK = (
        "or the risk justifies them (for example security, data-integrity, or destructive-action "
        "changes)"
    )
    # Feature 027 US-001: the 026 sentences that read as "every suite" are replaced, not kept.
    REPLACED = (
        "the broader verification the project and story require",
        "leave the broader verification to the final part",
        "follow the verification scope stated in the assignment",
        "why a broader suite was or was not run",
        "state the verification scope in each engineer assignment",
        "ask for the broader checks the project and story require in the final part",
        "do not request every suite by default",
    )

    def assert_replaced_sentences_absent(self, path):
        text = normalized(path)
        self.assertEqual([phrase for phrase in self.REPLACED if phrase in text], [], str(path))

    def assert_phrases(self, path, phrases):
        text = normalized(path)
        self.assertEqual([phrase for phrase in phrases if phrase not in text], [], str(path))

    def test_shared_policy_and_outputs_state_staged_verification(self):
        for path in policy_copies():
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    *self.STAGES,
                    "at readiness, every required result must be no older than the last code "
                    "change it covers",
                    "nothing in factory guidance caps how often a full suite may run or removes a "
                    "required check",
                    self.PROJECT_RULES_PREVAIL,
                ))
                self.assert_replaced_sentences_absent(path)

    def test_root_policy_copies_match_packaged_outputs(self):
        for path in POLICY_OUTPUTS:
            with self.subTest(path=str(path)):
                self.assertEqual(
                    (ROOT / path).read_text(encoding="utf-8"),
                    (ROOT / PACKAGED_ASSETS / path).read_text(encoding="utf-8"),
                )

    def test_engineer_copies_state_staged_verification_and_handoff_evidence(self):
        for path in role_copies("engineer"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    *self.STAGES,
                    "and state why",
                    "at readiness, have results for every required check that are no older than "
                    "the last code change they cover",
                    "follow the verification level and scope stated in the assignment; an "
                    "intermediate part of a story is not story completion, so run focused checks "
                    "for it",
                    self.PROJECT_RULES_PREVAIL,
                    "nothing here caps full-suite runs or removes a required check",
                    "investigate or narrow a failing check before rerunning it unchanged",
                    "one deliberate rerun to test for flakiness is acceptable",
                    "run expensive suites one at a time unless the project states parallel runs "
                    "are safe",
                    "state which checks ran, at which verification level, on what code state "
                    "(commit plus uncommitted changes), and why an expensive broad run was or was "
                    "not made",
                    "deliver the coherent assigned story, including its tasks, tests, and "
                    "integration, rather than stopping after each task",
                ))
                self.assert_replaced_sentences_absent(path)

    def test_lead_copies_state_engineer_verification_scope(self):
        for path in role_copies("lead"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "choose the verification level for each story, story verification by default, "
                    "and state it and the expected scope in each engineer and qa assignment",
                    "treat intermediate engineer parts of one story as intermediate and ask for "
                    "focused checks",
                    "affected checks and regression coverage in remediation, with broader checks "
                    "when the change, an earlier failure, or the risk justifies them",
                    "do not order a duplicate broad run, or an expensive whole-application suite at "
                    "story level, without a stated reason",
                ))
                self.assert_replaced_sentences_absent(path)

    def test_claude_lead_copies_limit_repetition_after_corrections(self):
        for root in (ROOT, ROOT / PACKAGED_ASSETS):
            path = root / ".claude/agents/factory-lead.md"
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "after corrections, repeat only affected checks, with broader repetition only "
                    "when the change or its risk justifies it, and obtain a focused re-review",
                ))

    def test_qa_copies_reuse_current_engineer_evidence_but_verify_acceptance(self):
        for path in role_copies("qa"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "for broad suites, you may rely on current engineer evidence for the same tree "
                    "and rerun them only when you doubt that evidence, the tree has changed, or the "
                    "project requires it",
                    "always independently verify the acceptance scenarios and anything you doubt",
                ))
                self.assertNotIn("run available checks directly", normalized(path))

    def test_no_continuous_all_suite_or_capped_full_suite_defaults(self):
        cap = re.compile(
            r"\b(?:at most|no more than|only once|once per (?:story|part|cycle|feature)|twice|"
            r"maximum|limited to|limit of)\b"
        )
        continuous = re.compile(r"checks? continuously|continuously while (?:developing|implementing)")
        # Feature 027 US-001: every level-bearing asset, including Code Reviewer and the handoff skill.
        paths = level_assets()
        self.assertEqual(len(paths), 5 + 16 + 5)
        for path in paths:
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assertIsNone(continuous.search(text))
                self.assertNotIn("must be current", text)
                self.assertNotIn("have current results", text)
                self.assertNotIn("all suites", text)
                self.assertNotIn("once per feature", text)
                for sentence in re.split(r"(?<=[.;])\s", text):
                    if "full suite" in sentence or "full-suite" in sentence:
                        self.assertIsNone(cap.search(sentence), sentence)

    def test_cap_pattern_rejects_a_full_suite_limited_per_feature(self):
        cap = re.compile(r"\bonce per (?:story|part|cycle|feature)\b")
        self.assertIsNotNone(cap.search("run the full suite once per feature"))

    def test_high_tier_failure_cases_remain_covered_by_the_wording(self):
        # A project rule requiring full suites prevails over the staged default.
        for path in policy_copies() + role_copies("engineer"):
            with self.subTest(case="project rule prevails", path=str(path)):
                self.assert_phrases(path, (self.PROJECT_RULES_PREVAIL,))
        # A high-risk remediation still justifies broader checks, with explicit examples.
        for path in policy_copies() + role_copies("engineer"):
            with self.subTest(case="high-risk remediation", path=str(path)):
                self.assert_phrases(path, (self.HIGH_RISK,))
        # A blocking defect is still remediated and never presented as a limitation.
        blocking = {
            Path(".claude/agents/factory-lead.md"): (
                "assign corrections only for blocking findings, and for story-blocking existing "
                "defects only when proportionate and in scope",
            ),
            LEAD_PROFILE: (
                "coordinate narrow engineer corrections for introduced regressions before story "
                "acceptance",
            ),
        }
        for path, phrases in blocking.items():
            for root in (ROOT, ROOT / PACKAGED_ASSETS):
                with self.subTest(case="blocking defect", path=str(root / path)):
                    self.assert_phrases(root / path, (
                        *phrases,
                        "an unresolved blocking finding",
                        "is never a limitation",
                    ))
        for path in policy_copies():
            with self.subTest(case="remediation reruns", path=str(path)):
                self.assert_phrases(path, ("add relevant regression coverage, rerun affected checks",))


TRIAGE_FIXTURE = Path("tests/fixtures/triage_findings.md")
ROLE_COPIES = {
    "engineer": (Path(".claude/agents/engineer.md"), ENGINEER_PROFILE),
    "lead": (Path(".claude/agents/factory-lead.md"), LEAD_PROFILE),
    "qa": (Path(".claude/agents/qa-engineer.md"), QA_PROFILE),
    "reviewer": (Path(".claude/agents/code-reviewer.md"), REVIEWER_PROFILE),
}


def copies(role):
    return [root / path for path in ROLE_COPIES[role] for root in (ROOT, ROOT / PACKAGED_ASSETS)]


HANDOFF_SKILL = Path("skills/factory-handoff/SKILL.md")


def handoff_copies():
    found = [ROOT / "factory-source/shared" / HANDOFF_SKILL]
    for provider in (".claude", ".github"):
        found += [ROOT / provider / HANDOFF_SKILL, ROOT / PACKAGED_ASSETS / provider / HANDOFF_SKILL]
    return found


def level_assets():
    """Every asset that carries verification-level wording: policy, four roles, handoff skill."""
    return policy_copies() + [path for role in ROLE_COPIES for path in copies(role)] + handoff_copies()


def triage_rows():
    rows = []
    for line in (ROOT / TRIAGE_FIXTURE).read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if line.startswith("| TF-"):
            rows.append(dict(zip(
                ("id", "category", "source", "verdict", "severity", "finding", "expected", "rule"),
                cells,
            )))
    return rows


class FindingTriageProfileTests(unittest.TestCase):
    """Feature 026 US-002: first-pass checks, finding triage and remediation (FR-007 to FR-012)."""

    TRIAGE = (
        "by severity and origin",
        "blocking findings are unmet approved criteria, functional defects, introduced regressions "
        "(previously working behavior the story broke), material security, data-integrity, or "
        "reliability problems, and anything else that prevents acceptance",
        "cosmetic issues, polish, optional refactors, beyond-scope suggestions, and low-priority "
        "issues are non-blocking",
        "low severity in newly introduced code does not make a finding blocking",
        "a non-blocking finding never starts a remediation cycle on its own",
        "a verdict label such as pass with findings never decides",
        "classify a finding with no severity yourself from its content, treating it as "
        "acceptance-blocking when unsure",
        "one consolidated, bounded remediation",
        "adding small in-scope non-blocking items only in files it already changes",
        "stop iterating once the requirements and quality gates are met; a re-review that returns "
        "only new non-blocking suggestions ends iteration",
        "record unaddressed non-blocking findings in the story's `summary.md` as deferred or "
        "optional and list them at the checkpoint",
    )
    LABEL = (
        "blocking or non-blocking, with a one-line reason tied to the approved criteria, the risk, "
        "or the defect"
    )

    def assert_phrases(self, path, phrases):
        text = normalized(path)
        self.assertEqual([phrase for phrase in phrases if phrase not in text], [], str(path))

    def test_engineer_copies_check_interactions_proportionately_before_handoff(self):
        for path in copies("engineer"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "before the first formal handoff, check user-facing work in proportion to the "
                    "change",
                    "exercise the plan's acceptance-critical interaction expectations",
                    "navigation and browser history, validation and errors, unsaved changes and "
                    "destructive confirmations, state preservation, loading, failure and recovery, "
                    "keyboard and focus, and behavioral acceptance criteria",
                    "use the running app or existing browser tests",
                    "report each planned expectation as exercised, with how, or not exercised, with why",
                    "a trivial change needs no fixed checklist, and this adds no qa step inside "
                    "engineering",
                ))

    def test_qa_and_reviewer_copies_label_each_finding(self):
        for role in ("qa", "reviewer"):
            for path in copies(role):
                with self.subTest(path=str(path)):
                    text = normalized(path)
                    if path.name.endswith(".agent.md"):
                        # Copilot defines the existing field rather than adding a new one.
                        self.assertIn("give acceptance impact as " + self.LABEL, text)
                    else:
                        self.assertIn("label each finding " + self.LABEL, text)

    def test_copilot_reviewer_flags_by_severity_and_origin(self):
        for root in (ROOT, ROOT / PACKAGED_ASSETS):
            path = root / REVIEWER_PROFILE
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assertIn(
                    "flag blocking findings, including introduced regressions (previously working "
                    "behavior the story broke), for correction before story acceptance", text)
                self.assertIn(
                    "origin identifies who owns a finding, and severity decides whether it blocks", text)
                self.assertNotIn("flag introduced regressions for correction", text)

    def test_lead_copies_triage_by_severity_and_origin_and_stop_when_gates_are_met(self):
        for path in copies("lead"):
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assert_phrases(path, self.TRIAGE)
                # The origin-only rules are replaced, not left to contradict the new one.
                self.assertNotIn("assign corrections only for introduced regressions", text)
                self.assertNotIn("classify both origin and story impact", text)
                self.assertNotIn("classify each qa or review finding by origin and story impact", text)

    def test_copilot_known_issue_routing_is_narrowed_to_unrelated_defects(self):
        for root in (ROOT, ROOT / PACKAGED_ASSETS):
            path = root / LEAD_PROFILE
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assertIn("record relevant unrelated pre-existing findings once", text)
                self.assertNotIn("unrelated or deferred findings", text)
                self.assertIn(
                    "non-blocking findings deferred from the current story go in its `summary.md`, "
                    "not this mechanism", text)
                self.assertIn(
                    "introduced regressions** are previously working behavior that the evidence "
                    "shows the current story's changes broke", text)
                self.assertIn(
                    "do not include them in the correction assignment unless they are small, in "
                    "scope, and in files the remediation already changes", text)

    def test_fixture_covers_every_quickstart_category_with_expected_triage(self):
        rows = triage_rows()
        self.assertEqual([row["category"] for row in rows], [
            "Unmet criterion", "Regression under PASS WITH FINDINGS", "Major UX finding",
            "Low naming issue in new code", "Optional refactor", "Beyond-scope suggestion",
            "No severity", "Uncertain scope",
        ])
        expected = {row["id"]: row["expected"] for row in rows}
        self.assertEqual(expected, {
            "TF-1": "Blocking", "TF-2": "Blocking", "TF-3": "Blocking", "TF-4": "Non-blocking",
            "TF-5": "Non-blocking", "TF-6": "Non-blocking", "TF-7": "Blocking",
            "TF-8": "Blocking-unclear scope: present to owner, not deferred or presumed pre-existing",
        })

    # US-002 QA round 2: TF-7 was presumed pre-existing or gated on scope without evidence. TF-7 now
    # concerns behavior the editing story changes; TF-8 keeps the out-of-scope deletion case.
    NO_PRESUMPTION = (
        "never presume a finding pre-existing, out of scope, or non-blocking without evidence",
        "neither defer nor silently record a blocking finding whose scope is uncertain: include it in "
        "the consolidated remediation when it concerns behavior the story changes, and otherwise "
        "present it to the owner as a decision at the checkpoint",
        "out-of-scope or material corrections still go to the owner",
    )

    def test_fixture_separates_in_scope_tf7_from_uncertain_scope_tf8(self):
        rows = {row["id"]: row for row in triage_rows()}
        in_scope, unclear = rows["TF-7"], rows["TF-8"]
        self.assertIn("saving an edit", in_scope["finding"].lower())
        self.assertNotIn("delet", in_scope["finding"].lower())
        self.assertIn("deleting an order", unclear["finding"].lower())
        for row in (in_scope, unclear):
            self.assertEqual((row["source"], row["verdict"], row["severity"]),
                             ("QA", "PASS WITH FINDINGS", ""))
        intro = (ROOT / TRIAGE_FIXTURE).read_text(encoding="utf-8").split("| ID |")[0]
        self.assertIn("not order deletion", " ".join(intro.split()))

    def test_lead_copies_never_presume_origin_scope_or_non_blocking_without_evidence(self):
        for path in copies("lead"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, self.NO_PRESUMPTION)

    def test_copilot_lead_direct_blocker_uncertainty_does_not_override_acceptance_triage(self):
        for root in (ROOT, ROOT / PACKAGED_ASSETS):
            path = root / LEAD_PROFILE
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assert_phrases(path, (
                    "if this blocking status is unclear, report that uncertainty (this concerns "
                    "implementation and verification blockers, not acceptance triage, which treats an "
                    "unsure finding as acceptance-blocking)",
                ))
                self.assertNotIn("; if blocking status is unclear,", text)

    def test_triage_rule_wording_covers_every_fixture_category(self):
        for row in triage_rows():
            phrases = [phrase.strip().lower() for phrase in row["rule"].split(" + ")]
            for path in copies("lead"):
                with self.subTest(finding=row["id"], path=str(path)):
                    self.assert_phrases(path, phrases)

    def test_high_tier_failure_cases_stay_blocking(self):
        rows = {row["id"]: row for row in triage_rows()}
        # PASS WITH FINDINGS with a substantive defect is still blocking: the label never decides.
        regression = rows["TF-2"]
        self.assertEqual((regression["verdict"], regression["severity"], regression["expected"]),
                         ("PASS WITH FINDINGS", "Low", "Blocking"))
        # A finding with no severity is classified by Lead and is blocking when Lead is unsure.
        unlabelled = rows["TF-7"]
        self.assertEqual((unlabelled["severity"], unlabelled["expected"]), ("", "Blocking"))
        for path in copies("lead"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "a verdict label such as pass with findings never decides",
                    "treating it as acceptance-blocking when unsure",
                    "an unresolved blocking finding",
                    "is never a limitation",
                ))

    # Code Review F1 / QA N1: origin never gates correcting a blocking in-scope finding (FR-010,
    # FR-011, SC-003); a blocking uncertain-origin finding such as TF-7 joins the first remediation.
    ORIGIN_RULE = (
        "correct a blocking finding within the story's scope in the consolidated remediation "
        "whatever its origin, including when its origin is uncertain; no origin check gates it"
    )

    def test_policy_copies_let_severity_decide_and_correct_blocking_findings_whatever_origin(self):
        for path in policy_copies():
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assert_phrases(path, (
                    "severity decides whether a finding blocks; a non-blocking finding never starts "
                    "a remediation cycle on its own",
                    self.ORIGIN_RULE,
                    "out-of-scope or material corrections still go to the owner",
                    "do not repair unrelated findings, or uncertain-origin findings that are not "
                    "blocking",
                ))
                self.assertNotIn("do not repair unrelated or uncertain-origin findings", text)

    def test_copilot_engineer_copies_qualify_uncertain_origin_to_non_blocking_findings(self):
        for root in (ROOT, ROOT / PACKAGED_ASSETS):
            path = root / ENGINEER_PROFILE
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assert_phrases(path, (
                    "do not repair unrelated defects or uncertain-origin findings that are not "
                    "blocking",
                    "correct a blocking finding within the story's scope that lead assigns whatever "
                    "its origin, including when its origin is uncertain",
                ))
                # Every remaining uncertain-origin no-repair rule is limited to non-blocking findings.
                for match in re.finditer(r"do not repair[^.]*uncertain-origin findings[^.,]*", text):
                    self.assertIn("that are not blocking", match.group(0))

    def test_lead_copies_correct_blocking_findings_whatever_origin(self):
        for path in copies("lead"):
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assert_phrases(path, (
                    self.ORIGIN_RULE,
                    "it affects the origin label, not whether a blocking finding is corrected",
                    "out-of-scope or material corrections still go to the owner",
                    "treating it as acceptance-blocking when unsure",
                ))
                self.assertNotIn("or authorize a repair", text)

    def test_lead_copies_check_own_provider_browser_line_and_honor_user_level_confirmation(self):
        for path in copies("lead"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "`python scripts/check_factory_readiness.py` for your own provider; a dual "
                    "install prints one line per provider, prefixed `claude code:` or `copilot:`",
                    "before declaring limited, if the owner has confirmed the browser tools are "
                    "configured at user level, which the readiness check does not inspect, dispatch "
                    "a normal review instead",
                    "tell the owner once",
                    "never substitute an agent with shell access or re-dispatch the review",
                ))


# Feature 027 US-001: six representative assignments, each mapped to the rule wording that must
# exist for it, keyed by the asset group that carries the rule (policy, a role, or the handoff skill).
REPRESENTATIVE_ASSIGNMENTS = {
    "ordinary story": {
        "policy": (
            "story verification is the default during a story",
            "the full application e2e suite and other expensive whole-application suites are not a "
            "story default",
            "inexpensive whole-project checks such as typecheck, lint, or a fast unit suite are "
            "acceptable at story level",
        ),
        "lead": (
            "choose the verification level for each story, story verification by default, and "
            "state it and the expected scope in each engineer and qa assignment",
            "do not ask the owner about routine test selection",
        ),
        "engineer": (
            "follow the verification level and scope stated in the assignment",
            "prefer the application's existing targeted commands and the test runner's filters",
        ),
        "qa": ("for broad suites, you may rely on current engineer evidence for the same tree",),
        "handoff": (
            "state the verification level (story, feature-completion, or release) and the "
            "expected scope in each engineer and qa assignment",
        ),
    },
    "risky story": {
        "policy": (
            "broaden verification as the risk requires, up to the full suites, and state which "
            "risk applied",
            "authentication or authorization",
        ),
        "lead": (
            "when one of the shared policy's risks applies, broaden verification for that story "
            "and name the risk in the assignment",
        ),
        "qa": ("expand testing when the risk or a suspicious result justifies it",),
    },
    "final story": {
        "policy": (
            "feature-completion verification runs on the delivered tree of the final story of a "
            "feature",
            "with no additional owner approval",
        ),
        "lead": (
            "name feature-completion verification in the assignment for the final story of a "
            "feature, whichever story is last delivered",
            '"feature-completion verification: ran", with the commands, outcomes, and code state',
            '"feature-completion verification: not run; feature not complete"',
        ),
        "engineer": (
            "when the assignment names feature-completion verification (the final story of a "
            "feature), run it on the delivered tree and report the commands and outcomes",
        ),
    },
    "small remediation": {
        "policy": ("during remediation, run affected checks and regression coverage",),
        "lead": (
            "affected checks and regression coverage in remediation",
            "preserve valid existing evidence",
        ),
        "qa": (
            "a re-check after remediation covers the corrected defect, the affected regression "
            "paths, and the actual change, not the whole pass",
        ),
        "reviewer": ("after remediation, review the focused diff and what it affects",),
    },
    "release preparation": {
        "policy": (
            "release verification is what the application's release policy and risk require "
            "before a consequential release, and is never reduced",
        ),
        "lead": (
            "where the application states no release policy, say so, propose the checks, and "
            "report what ran",
            "never reduce a mandatory release check, and do not deploy or publish without owner "
            "authorization",
        ),
    },
    "project full-suite rule": {
        "policy": (
            "they are defaults that risk, project rules, and security obligations override",
            "nothing in factory guidance caps how often a full suite may run or removes a "
            "required check",
            "stronger constitution or project testing rules prevail",
        ),
        "engineer": (
            "stronger constitution or project testing rules prevail, and nothing here caps "
            "full-suite runs or removes a required check",
        ),
        "qa": ("or the project requires it",),
    },
}


def group_copies(group):
    if group == "policy":
        return policy_copies()
    if group == "handoff":
        return handoff_copies()
    return copies(group)


class VerificationLevelProfileTests(unittest.TestCase):
    """Feature 027 US-001: story, feature-completion and release verification (FR-001 to FR-014)."""

    LEVELS = "verification has three levels: story, feature-completion, and release"
    POLICY = (
        LEVELS,
        "they are defaults that risk, project rules, and security obligations override",
        "story verification is the default during a story: focused verification of the story and "
        "what it could plausibly affect",
        "affected unit, component, and integration checks, regression checks for directly affected "
        "behavior, targeted e2e for the story's journeys where the application has e2e tests, and "
        "essential smoke checks for critical shared behavior",
        "with evidence for every approved acceptance criterion and coverage of affected "
        "dependencies and plausible regressions",
        "the full application e2e suite and other expensive whole-application suites are not a "
        "story default",
        "inexpensive whole-project checks such as typecheck, lint, or a fast unit suite are "
        "acceptable at story level",
        "feature-completion verification runs on the delivered tree of the final story of a "
        "feature (whichever story is last delivered, including the only story of a single-story "
        "feature), as part of that story's readiness and with no additional owner approval",
        "the relevant feature tests, the feature's e2e workflows, cross-story interactions, the "
        "application's broader regression suites, and build, typecheck, and lint, as applicable",
        "release verification is what the application's release policy and risk require before a "
        "consequential release, and is never reduced",
    )
    BROADEN = (
        "within a story, broaden verification as the risk requires, up to the full suites, and "
        "state which risk applied"
    )
    RISKS = (
        "authentication or authorization",
        "security-sensitive behavior",
        "payments or billing",
        "data migrations or destructive operations",
        "shared infrastructure",
        "architecture or major dependencies",
        "a critical user workflow",
        "the test infrastructure",
        "when a failure suggests a wider problem",
    )
    NEVER_DEFERRED = "a failing required check is never deferred to a later level"
    OWN_CRITERIA = (
        "every story meets its own acceptance criteria before it is presented to the owner"
    )
    PREVAIL = "stronger constitution or project testing rules prevail"
    NO_CAP = "nothing in factory guidance caps how often a full suite may run or removes a required check"
    RAN = '"feature-completion verification: ran", with the commands, outcomes, and code state'
    NOT_RUN = '"feature-completion verification: not run; feature not complete"'
    # Wording that would move testing to the end of a feature, or defer a failure to a later level.
    END_OF_FEATURE = re.compile(
        r"\b(?:defer|leave|move|postpone|save|keep)\w*\b[^.;]*\b(?:test|check|verif|suite)\w*[^.;]*"
        r"\b(?:to|until|for) (?:the end of (?:the|a) feature|feature completion|the final story|"
        r"release)\b"
    )

    def assert_phrases(self, path, phrases):
        text = normalized(path)
        self.assertEqual([phrase for phrase in phrases if phrase not in text], [], str(path))

    def test_policy_copies_define_the_three_levels_in_one_bullet(self):
        for path in policy_copies():
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (*self.POLICY, self.BROADEN, *self.RISKS,
                                           self.NEVER_DEFERRED, self.OWN_CRITERIA))
                bullets = [
                    " ".join(bullet.lower().split())
                    for bullet in re.split(r"\n- ", path.read_text(encoding="utf-8"))
                ]
                defining = [bullet for bullet in bullets if self.LEVELS in bullet]
                self.assertEqual(len(defining), 1)
                bullet = defining[0].split(" ## ")[0]
                for phrase in (*self.POLICY, self.BROADEN, *self.RISKS, self.NEVER_DEFERRED,
                               self.OWN_CRITERIA):
                    self.assertIn(phrase, bullet)
                # "No cap" and "project rules prevail" stay only in the staged-verification bullet.
                self.assertNotIn(self.PREVAIL, bullet)
                self.assertNotIn("caps how often", bullet)
                text = normalized(path)
                self.assertEqual(text.count(self.PREVAIL), 1)
                self.assertEqual(text.count(self.NO_CAP), 1)
                staged = [item for item in bullets if item.startswith("verify in stages")]
                self.assertEqual(len(staged), 1)
                self.assertIn(self.PREVAIL, staged[0])
                self.assertIn(self.NO_CAP, staged[0])

    def test_levels_are_defined_once_and_role_files_only_refer_to_them(self):
        for group in ("engineer", "lead", "qa", "reviewer", "handoff"):
            for path in group_copies(group):
                with self.subTest(path=str(path)):
                    text = normalized(path)
                    self.assertNotIn(self.LEVELS, text)
                    self.assertNotIn("is the default during a story", text)
                    self.assertNotIn("caps how often", text)
                    if group != "engineer":  # Engineer keeps its Feature 026 sentence unchanged.
                        self.assertNotIn(self.PREVAIL, text)

    def test_engineer_copies_follow_the_assigned_level_and_report_it(self):
        for path in copies("engineer"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "run story verification once when the coherent story is complete, against the "
                    "delivered tree",
                    "follow the verification level and scope stated in the assignment; an "
                    "intermediate part of a story is not story completion, so run focused checks "
                    "for it",
                    "when the assignment names feature-completion verification (the final story of "
                    "a feature), run it on the delivered tree and report the commands and outcomes",
                    "prefer the application's existing targeted commands and the test runner's "
                    "filters, report the commands you used, and report an overly broad default "
                    "test command to factory lead as a finding",
                    "state which checks ran, at which verification level, on what code state "
                    "(commit plus uncommitted changes), and why an expensive broad run was or was "
                    "not made",
                    # Feature 026 sentences that this story must leave untouched.
                    "investigate or narrow a failing check before rerunning it unchanged; one "
                    "deliberate rerun to test for flakiness is acceptable",
                    "run expensive suites one at a time unless the project states parallel runs "
                    "are safe",
                ))

    def test_lead_copies_choose_state_and_record_the_level(self):
        for path in copies("lead"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "choose the verification level for each story, story verification by default, "
                    "and state it and the expected scope in each engineer and qa assignment",
                    "treat intermediate engineer parts of one story as intermediate and ask for "
                    "focused checks",
                    "name feature-completion verification in the assignment for the final story of "
                    "a feature, whichever story is last delivered",
                    "preserve valid existing evidence, and do not order a duplicate broad run, or "
                    "an expensive whole-application suite at story level, without a stated reason",
                    "when one of the shared policy's risks applies, broaden verification for that "
                    "story and name the risk in the assignment",
                    "do not ask the owner about routine test selection",
                    "before a consequential release, follow the application's release policy and "
                    "risk; where the application states no release policy, say so, propose the "
                    "checks, and report what ran; never reduce a mandatory release check, and do "
                    "not deploy or publish without owner authorization",
                    "in the final story's `summary.md`, state either " + self.RAN + ", or "
                    + self.NOT_RUN + "; never report a feature complete without the first",
                ))

    def test_root_copilot_lead_still_differs_from_the_packaged_copy(self):
        root = (ROOT / LEAD_PROFILE).read_text(encoding="utf-8")
        packaged = (ROOT / PACKAGED_ASSETS / LEAD_PROFILE).read_text(encoding="utf-8")
        self.assertNotEqual(root, packaged)
        self.assertIn("Bound the Engineer assignment to the current story's identifier", root)
        self.assertNotIn("Bound the Engineer assignment to the current story's identifier", packaged)

    def test_qa_copies_keep_and_extend_the_broad_suite_sentence(self):
        for path in copies("qa"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "for broad suites, you may rely on current engineer evidence for the same tree "
                    "and rerun them only when you doubt that evidence, the tree has changed, or the "
                    "project requires it; always independently verify the acceptance scenarios and "
                    "anything you doubt. add focused checks where coverage is missing, and expand "
                    "testing when the risk or a suspicious result justifies it. a re-check after "
                    "remediation covers the corrected defect, the affected regression paths, and "
                    "the actual change, not the whole pass.",
                ))

    def test_reviewer_copies_assess_evidence_without_gaining_tools(self):
        tools = {
            Path(".claude/agents/code-reviewer.md"): "tools: Read, Grep, Glob",
            REVIEWER_PROFILE: 'tools: ["read", "grep", "glob"]',
        }
        for relative, line in tools.items():
            for root in (ROOT, ROOT / PACKAGED_ASSETS):
                path = root / relative
                with self.subTest(path=str(path)):
                    self.assert_phrases(path, (
                        "assess the verification evidence, untested behavior, and material risk, "
                        "and name any additional check that would add meaningful confidence; a "
                        "review is never by itself a reason to run a suite. after remediation, "
                        "review the focused diff and what it affects.",
                    ))
                    raw = path.read_text(encoding="utf-8")
                    self.assertIn(line, raw.splitlines())
                    self.assertRegex(" ".join(raw.split()),
                                     r"[Dd]o not edit files, run commands, or delegate")

    def test_handoff_copies_state_the_level_in_assignments_and_results(self):
        for path in handoff_copies():
            with self.subTest(path=str(path)):
                paragraphs = [
                    " ".join(paragraph.lower().split())
                    for paragraph in re.split(r"\n[ \t]*\n", path.read_text(encoding="utf-8"))
                ]
                assignment = [item for item in paragraphs if item.startswith("select specialists")]
                result = [item for item in paragraphs if item.startswith("return the outcome")]
                self.assertEqual((len(assignment), len(result)), (1, 1))
                self.assertIn(
                    "state the verification level (story, feature-completion, or release) and the "
                    "expected scope in each engineer and qa assignment.", assignment[0])
                self.assertIn(
                    "state the verification level, the code state the checks ran on, and the "
                    "reason for any expensive broad run.", result[0])

    def test_no_asset_sets_a_numeric_threshold_for_expensive(self):
        threshold = re.compile(r"expensive[^.;]*\b\d+(?:\.\d+)? ?(?:s|sec|seconds?|min|minutes?)\b")
        for path in level_assets():
            with self.subTest(path=str(path)):
                self.assertIsNone(threshold.search(normalized(path)))

    def test_representative_assignments_map_to_existing_rule_wording(self):
        self.assertEqual(list(REPRESENTATIVE_ASSIGNMENTS), [
            "ordinary story", "risky story", "final story", "small remediation",
            "release preparation", "project full-suite rule",
        ])
        for assignment, rules in REPRESENTATIVE_ASSIGNMENTS.items():
            self.assertIn("policy", rules)
            for group, phrases in rules.items():
                for path in group_copies(group):
                    with self.subTest(assignment=assignment, path=str(path)):
                        self.assert_phrases(path, phrases)

    # High-tier failure cases (plan, US-001).

    def test_failure_case_1_a_project_rule_requiring_a_full_suite_prevails(self):
        for path in policy_copies():
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    self.PREVAIL, self.NO_CAP,
                    "they are defaults that risk, project rules, and security obligations override",
                ))
        for path in copies("engineer"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    self.PREVAIL + ", and nothing here caps full-suite runs or removes a required "
                    "check",
                ))
        for path in copies("qa"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, ("or the project requires it",))

    def test_failure_case_2_a_risky_story_broadens_with_the_risk_named(self):
        for path in policy_copies():
            with self.subTest(path=str(path)):
                text = normalized(path)
                start = text.index(self.BROADEN)
                sentence = text[start:text.index(". ", start)]
                self.assertEqual([risk for risk in self.RISKS if risk not in sentence], [])
        for path in copies("lead"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (
                    "broaden verification for that story and name the risk in the assignment",
                ))

    def test_failure_case_3_a_failing_required_check_is_never_deferred(self):
        for path in policy_copies():
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (self.NEVER_DEFERRED,))
        for path in copies("lead"):
            with self.subTest(path=str(path)):
                self.assert_phrases(path, ("a failing required check", "is never a limitation"))
        for path in level_assets():
            with self.subTest(path=str(path)):
                self.assertIsNone(self.END_OF_FEATURE.search(normalized(path)))

    def test_failure_case_4_feature_completion_verification_cannot_be_silently_omitted(self):
        for path in copies("lead"):
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assert_phrases(path, (
                    self.RAN, self.NOT_RUN,
                    "never report a feature complete without the first",
                ))
                self.assertRegex(
                    text,
                    r"on the final story of a feature, a failed or missing feature-completion "
                    r"verification is a failing or missing required check: the story is `?not "
                    r"ready`? and the feature is not complete",
                )
        for path in policy_copies():
            with self.subTest(path=str(path)):
                self.assert_phrases(path, ("as part of that story's readiness",))

    def test_failure_case_5_no_level_caps_how_often_a_suite_runs(self):
        cap = re.compile(
            r"\b(?:at most|no more than|only once|once per (?:story|part|cycle|feature)|twice|"
            r"maximum|limited to|limit of)\b"
        )
        for path in level_assets():
            with self.subTest(path=str(path)):
                text = normalized(path)
                for sentence in re.split(r"(?<=[.;])\s", text):
                    if re.search(r"full[- ]suite|e2e suite|regression suites|whole-application", sentence):
                        self.assertIsNone(cap.search(sentence), sentence)
        for path in policy_copies():
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (self.NO_CAP,))

    def test_failure_case_6_every_story_meets_its_own_criteria(self):
        for path in policy_copies():
            with self.subTest(path=str(path)):
                self.assert_phrases(path, (self.OWN_CRITERIA,))
        for path in level_assets():
            with self.subTest(path=str(path)):
                text = normalized(path)
                self.assertIsNone(self.END_OF_FEATURE.search(text))
                self.assertNotIn("end of the feature", text)
                self.assertNotIn("end of a feature", text)

    def test_end_of_feature_pattern_detects_deferred_testing(self):
        for sample in (
            "leave the broader verification to the final story",
            "defer e2e tests until the end of the feature",
            "postpone the failing check to feature completion",
            "move the remaining checks to release",
        ):
            with self.subTest(sample=sample):
                self.assertIsNotNone(self.END_OF_FEATURE.search(sample))
