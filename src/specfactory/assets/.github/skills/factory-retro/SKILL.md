---
name: factory-retro
description: Review the current development session using available evidence and create a concise retrospective report.
disable-model-invocation: true
---

# Factory Retrospective

Run only when the owner manually invokes `/factory-retro`. The normal invocation has no arguments and requires no setup or follow-up questions. Review the current development session by default; do not start a retrospective automatically, monitor work in the background, or invoke yourself.

## Review the available evidence

Use only the current conversation and project evidence you can actually inspect. Review the activity that is available and relevant to:

- Factory Lead coordination, decisions, specialist delegation, and handoffs;
- instructions, context management, exploration, and repeated work;
- tool use and retries;
- specification, planning, implementation, testing, code review, and approval gates;
- workflow bottlenecks and observable development-quality concerns; and
- usage, duration, or cost only when directly supported by available evidence.

Distinguish actions directly visible in the conversation from statements or records found in project artifacts. Inspect only relevant artifacts needed to understand the session; do not imply that an artifact proves an unobserved action. Identify the project and session or feature only when the available evidence supports it. Classify findings as application-specific or potential Factory-wide; do not generalize an application-specific issue without supporting evidence.

You may review current conversation context and accessible project files, but do not assume access to earlier or hidden conversation history, other agents' activity, execution telemetry beyond the recorded Factory analytics files described below, or any unavailable source. State which relevant evidence was unavailable or not inspected. Do not invent actions, decisions, handoffs, causes, identity, timings, token counts, costs, or other measurements. Treat a cause as unknown when evidence does not establish one.

When present, recorded Factory analytics are project evidence you may read: `specs/*/stories/*/execution-report.md`, `execution-events.jsonl`, and the Markdown printed by `python scripts/factory_events.py summary`, which writes nothing. Label what you take from them as recorded evidence, not observed in this conversation, keep values they report as unknown unknown, and treat their potentially redundant check flags as candidates to investigate, not confirmed waste.

Report a finding only when available evidence supports it. If evidence is insufficient, say so and provide no manufactured findings. Include positive observations only when supported by what you actually observed. Check existing instructions or guardrails before describing an observed gap.

## Create the report

Create one concise, standalone Markdown report in the current repository that a Factory Lead can understand without access to the source repository or session. Include:

- source project and reviewed session or feature, when known;
- review scope, including the conversation and project evidence actually inspected;
- evidence limitations and their effect on the review;
- an executive summary;
- prioritized findings, if supported;
- positive observations, when supported; and
- handoff guidance for Factory Lead investigation.

For each supported finding, distinguish:

- **Classification** — application-specific or potential Factory-wide, with no unsupported generalization.
- **Observed behavior** — what happened, separate from interpretation.
- **Evidence and provenance** — enough inline, safely shareable evidence and context to stand alone. Use a safe excerpt or faithful summary, redact sensitive details, and disclose material omissions and their effect. If evidence cannot safely be included, explain why and narrow or omit any claim it cannot support. References are supplementary only; never rely on an inaccessible reference as sole support.
- **Potential impact** — label possible effects as potential, not measured facts unless directly measured.
- **Suspected cause** — a hypothesis only when evidence supports one; otherwise state that the cause is unknown.
- **Recommendation** — an evidence-backed investigation or possible improvement, clearly separate from observation and hypothesis.
- **Priority and confidence** — give the priority's contextual basis and explain confidence or uncertainty.
- **Verification** — suggest an observable way to assess a future improvement.

Do not force a finding, cause, metric, or recommendation when evidence does not support one; state that it is unknown or unsupported, or omit it. Use usage, duration, or cost only when directly evidenced. Preserve helpful practices that the evidence supports. Do not recommend saving time at the expense of software quality, reliability, or appropriate verification.

State clearly that recommendations are evidence for Factory Lead evaluation and investigation, not authorization to implement them. If there are no supported findings, say so plainly. Keep the report limited to this session review; do not claim independent verification beyond the evidence included.

Choose the report destination from the reviewed scope:

- If the report covers exactly one clearly identified feature and that feature folder already exists, save it in that existing feature folder.
- If the report covers multiple features, the scope is unclear, or the work is unassociated with an existing feature folder, save it under `docs/retrospectives/`. Create that directory only as needed for this report.

For a report in an existing feature folder, use `retrospective.md`. If that name is occupied, use a non-conflicting numbered variant such as `retrospective-2.md`, continuing with another number as needed. No date is required in a feature-local filename.

For a report under `docs/retrospectives/`, use a dated Markdown filename. If the proposed name is occupied, choose a non-conflicting suffix and verify the selected name is unused before creating the report. Existing dated filenames remain safe and must never be overwritten. Never overwrite an existing report or edit any other project or Factory file. If you cannot create a new report safely, stop without modifying existing content and explain the limitation.

Do not implement recommendations, change application or Factory files, modify these instructions, or create monitoring, analytics, or other background behavior. The report is the only permitted repository change.
