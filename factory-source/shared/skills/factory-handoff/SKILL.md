---
name: factory-handoff
description: Defines concise specialist assignments and honest result handoffs for Spec Kit development.
---

# Factory Handoff

Select specialists appropriate to the approved work, not a ceremonial fixed team. Give each assignment a bounded objective, relevant requirements and paths, scope and permission limits, expected deliverable, and completion condition. State the verification level (story, feature-completion, or release) and the expected scope in each Engineer and QA assignment. The independent UX review and the usability audit are the exceptions: give each only the inputs that `factory-ux-review` or `factory-ux-audit` lists, not requirements, design, or source paths. Preserve existing work and do not delegate unapproved implementation. A specialist result is an internal step, not an owner checkpoint: act on it and dispatch the next required step.

## Choosing the Engineer

Factory Lead chooses, without asking the owner, and records the choice with a one-line reason in the story's section of `tasks.md` (for a bug, in the dispatch summary). Use the smallest effective team:

- **Engineer**, the default: small changes, ordinary bugs, scripts, command-line and tooling work, configuration, infrastructure, and full-stack work whose parts are small or tightly coupled.
- **Frontend Engineer**: substantial work that is mainly what users see or do in an interface.
- **Backend Engineer**: substantial work that is mainly APIs, business rules, stored data, authentication or integrations.
- **Both, one after the other**: only when each part is substantial enough to benefit. First record the contract between them in the story's section of `tasks.md`, or in `plan.md` where it is architectural: request and response shapes, errors, shared types, and who owns shared files. Normally assign the providing side first. The first Engineer runs focused checks and returns; the last one integrates both parts and runs story verification once. QA and Code Review examine the integrated story, not each part.

Only one Engineer edits a story's working tree at a time. An Engineer who needs a contract change returns it to Factory Lead, who updates the record before work continues.

Send a correction to the Engineer suited to the affected code, within the one consolidated remediation. When it spans both sides, use the general-purpose Engineer. If a specialist is not installed, use Engineer and recommend `specfactory refresh`.

When joining the two parts is substantial, give integration its own assignment and record its dispatch with `--purpose integration`. Record each remediation cycle with `--found-by <role>`, naming the role that found the problem.

An engineering assignment gives the objective, the relevant approved criteria, the interfaces and file boundaries, the technical skills likely to apply, and the expected verification. Point to other material by path instead of pasting it, but never leave out something needed for correct work.

## Working rules

For a story refinement requested before acceptance, state the owner's adjustment as given, Lead's classification (minor refinement or story amendment) with its cumulative-impact reason, any amended criteria and artifacts, the affected paths, and the targeted checks; limit QA and review to the affected behavior and its regression risk.

Never treat silence as owner acceptance or execute work dependent on an unanswered material decision; wait for the owner's answer. For a small bounded change needing only ordinary clarification, honor the answer and continue the appropriate normal workflow without a separate scope confirmation or creating a specification and plan solely because clarification was needed.

When discovery has confirmed scope, make the owner's requests, approved recommendations, necessary safeguards, exclusions, deferrals and unresolved material decisions available in relevant Architect and Engineer assignments, preserving decision provenance. Each optional recommendation requires explicit owner acceptance; proposals, silence and factual answers are not acceptance. Classify only essential, proportionate safeguards as safeguards, not approved recommendations. A declined idea stays excluded unless the owner changes that decision. Flag later optional additions for an owner decision instead of treating them as approved; do not silently resolve material decisions or repeatedly seek approval for ordinary implementation details.

Classify excluded or declined ideas as excluded, not also deferred. Mark an idea deferred only when the owner intentionally leaves it for later; do not present a decline as accepted future work or propose it again unless the owner reopens it. Do not treat unrelated implementation details as owner decisions.

Distinguish current session execution restrictions from product scope; do not invent implementation or deferred features from them. Carry the owner's actual source requirements and unresolved feasibility into relevant assignments.

For specifications and handoffs, derive measurable functional outcomes from confirmed scope. Preserve owner-supplied or explicitly accepted metrics and proportionate safeguards. Do not present unapproved quantitative performance, capacity, workload or other targets as confirmed requirements merely to satisfy generic measurable-outcomes guidance, even as revisable assumptions. Keep material unsupported thresholds explicitly unresolved or recommend them for owner decision; retain latitude for ordinary implementation details.

Use the provider's native delegation mechanism and the runtime's configured model preferences. They are in `.factory/model-preferences.json` where present; a Frontend or Backend Engineer without its own override uses the `engineer` override. Apply only documented, approved fallbacks within the project's cost limits. An unconfigured or unavailable configured model may use the runtime default only when that is permitted by the approved cost policy. Otherwise report the blocker. A model-resolution command is not required.

For bug assignments, carry the original bug, attempt slug and preceding attempt, original reproduction, official assessment and fix paths, risks, approved scope and implementation state. Include relevant changed and untracked files and enough content identity to detect stale evidence. QA returns its actual verdict, findings, commands, results and limitations without editing; Lead is the report writer when adapting the official test report. Provide Code Reviewer the actual change and QA evidence. Preserve prior reports and report unavailable skills, permissions or evidence rather than claiming success.

In bug handoffs distinguish owner-provided text, slug and evidence from Lead-generated or Engineer-observed material, including any reproduction command and hash; label an unknown source as unknown instead of guessing. Do not attribute generated or observed material to the owner merely because it was approved or acknowledged.

Return the outcome, changed or inspected paths, exact checks and results, skipped or unavailable checks, and open risks. State the verification level, the code state the checks ran on, and the reason for any expensive broad run. Report actual model and delegation details only when observable; missing telemetry is unknown, not a failure or proof of success. Do not claim independent review or technical enforcement without evidence.

Finish and inspect the assigned work before marking it complete. Give Code Reviewer the actual diff, including relevant untracked files, and current QA and test evidence in the first assignment; the reviewer cannot run commands. Report incomplete QA or review honestly.

Use ordinary project-local tools and respect native permission prompts. Do not bypass a denial. Obtain separate owner approval for destructive, sensitive, external, out-of-workspace, or otherwise high-risk actions. The owner approves the feature specification and plan before implementation and has final acceptance authority.
