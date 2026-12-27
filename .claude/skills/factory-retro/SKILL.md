---
name: factory-retro
description: Compare recorded Factory story executions and the current session, using only available evidence, and create one ranked retrospective report.
disable-model-invocation: true
---

# Factory Retrospective

Run only when the owner manually invokes `/factory-retro`; do not start a retrospective automatically, monitor work in the background, or invoke yourself. It is evidence-based and needs no database, dashboard, telemetry server, or transcript. It is read-only except for one new report.

## Choose the scope

- **No arguments** (the normal invocation; ask no follow-up questions): discover every `specs/*/stories/*/` record in the current repository, plus the current session.
- **Arguments**: any mix of story directories, event files, feature folders, or repository roots. Expand a feature folder or repository root to its `specs/*/stories/*/` directories. Records in other repositories are read only; nothing is written there.

The report states exactly which records and session evidence you read, and which you could not.

## Gather evidence

Read each story's `execution-report.md` and `execution-events.jsonl`, and other story artifacts only where they explain a record. You may run `python scripts/factory_events.py summary <paths>`, which is read-only and prints to stdout. Never run `report`, `summary --output`, `record`, `run`, or `hook`: they write files or events.

For the current session, use only what you can actually inspect: Factory Lead coordination, decisions, specialist delegation, and handoffs; instructions, context management, exploration, and repeated work; tool use and retries; specification, planning, implementation, testing, code review, and approval gates; workflow bottlenecks; and usage, duration, or cost only when directly supported. Do not assume access to earlier or hidden conversation history, other agents' activity, or execution telemetry beyond the recorded Factory analytics files.

Label recorded values as recorded evidence, not observed in this conversation, and distinguish actions directly visible in the conversation from statements or records found in project artifacts. Note each source's staleness: a report older than its events, or events without a report. Ignore unknown event types or fields and list them as limitations.

## Analyse

Compare the stories, quantifying for each where evidence allows:

- Engineering, QA, review, and UX passes, and Engineering passes and time by role where specialists were used;
- remediation cycles and their reasons, and which role found each problem;
- check time by class, and full-suite and E2E frequency;
- reruns on an unchanged tree and repeated failures;
- delegation failures (for example LIMITED or tooling-failure returns);
- owner interventions and waiting.

Mark each problem recurring (seen in two or more stories) or one-off. With a single story, say that recurrence cannot be assessed.

Keep two kinds of finding apart:

- **Instrumentation findings**: the records are missing or misleading, for example no check runs recorded despite reported test results, an interrupted or unusually long interval counted as work, the same command under different classes, inconsistent cycle and dispatch counts, or unknown event types.
- **Execution inefficiencies**: the Factory did avoidable work, for example repeated broad suites, a failing suite rerun unchanged, remediation of non-blocking findings, or repeated delegation failures.

For remediated findings, assess from recorded review outcomes and severities whether each was blocking or optional, and label that assessment "inferred".

## Write the report

Write one concise, standalone Markdown report that a Factory Lead can understand without access to the source repository or session. Include:

1. Source project and reviewed stories, session or feature, when known; review scope, with the evidence actually inspected, sources, and their staleness.
2. Evidence limitations and their effect on the review.
3. An executive summary that explicitly answers the seven questions: What is slowing the Factory down? What is the evidence? Does it recur? Which part of the Factory should change? What specific change should be made? What improvement should we expect? How will we verify it?
4. The story comparison.
5. Prioritized findings, under **Instrumentation findings** and **Execution inefficiencies**.
6. Ranked recommendations, ordered by expected impact, confidence, implementation cost, and regression risk.
7. Positive observations only when supported, and handoff guidance for Factory Lead investigation.

For each material finding give:

- **Priority** and **confidence**, with their basis.
- **Classification**: application-specific or potential Factory-wide; do not generalize an application-specific issue without supporting evidence. Also recurring or one-off.
- **Observed behavior**, separate from interpretation.
- **Evidence and provenance**, with the source story: enough inline, safely shareable evidence and context to stand alone. Use a safe excerpt or faithful summary, redact sensitive details, and disclose material omissions and their effect. If evidence cannot safely be included, narrow or omit any claim it cannot support. References are supplementary only.
- **Potential impact**: potential, not measured, unless directly measured.
- **Suspected cause**: the likely root cause as a hypothesis, with its uncertainty; otherwise state that the cause is unknown.
- **Recommendation**: the corrective action and the specific target agent, skill, policy, or tool file and the instruction or behavior to change. Generic advice is not acceptable.
- **Verification**: a measurable outcome that shows whether the change worked.

Safeguards:

- Do not invent actions, decisions, handoffs, causes, identity, timings, token counts, costs, or other values. Values the records report as unknown stay unknown.
- Potentially redundant checks are candidates to investigate, not confirmed waste.
- Report a finding only when evidence supports it. If evidence is insufficient, say so; do not force a finding, cause, metric, or recommendation when evidence does not support one. If there are no supported findings, say so plainly.
- Check existing instructions or guardrails before describing a gap.
- Do not recommend saving time at the expense of software quality, reliability, or appropriate verification.
- State that recommendations are evidence for Factory Lead evaluation and investigation, not authorization to implement them.

## Save the report

- If the report covers exactly one clearly identified feature and that feature folder already exists in the current repository, save it in that existing feature folder. Use `retrospective.md`; if that name is occupied, use a numbered variant such as `retrospective-2.md`, continuing as needed. No date is required in a feature-local filename.
- If the report covers multiple features, the scope is unclear, or the work is unassociated with an existing feature folder, save it under `docs/retrospectives/` in the current repository. Create that directory only as needed for this report.

For a report under `docs/retrospectives/`, use a dated Markdown filename. If the proposed name is occupied, choose a non-conflicting suffix and verify the selected name is unused. Existing dated filenames remain safe. Never overwrite an existing report. If you cannot create a new report safely, stop without modifying existing content and explain why.

Do not implement recommendations, change agent, skill, policy, application, or Factory files, modify these instructions, or create monitoring, analytics, or other background behavior. The report is the only permitted repository change.
