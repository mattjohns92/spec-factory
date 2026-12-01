---
name: requirements-discovery
description: Interview the owner to clarify substantial or genuinely multi-dimensional requests, make recommendations, and confirm scope before specification. Use for such discovery or when explicitly invoked. Do not automatically invoke for a localized small change with only a few bounded decisions.
---

# Requirements Discovery

Use the conversation and available project evidence first: investigate answerable factual questions and do not repeat decisions already made. Keep small changes and bug fixes lightweight; do not manufacture an interview or an extra approval step. For a substantial request or genuinely multi-dimensional ambiguity, establish the problem, rationale, intended outcome and relevant users. Challenge assumptions, contradictions and unnecessary complexity; explore material gaps, edge cases, approaches, provider constraints where relevant, and realistic alternatives.

Assess smallness before ambiguity: a localized small change with one or a few bounded decisions needs only brief clarification, not full discovery or discovery scope confirmation. For example, an undecided choice of which vehicle-delete entry points need a confirmation dialog does not by itself warrant discovery. A short clarification for a clear small change is not full discovery. Do not invoke full discovery or require discovery scope confirmation solely because that clarification was needed. If the owner explicitly invokes this skill or actual discovery is otherwise appropriate, follow the scope-confirmation guidance below.

Never treat silence as owner acceptance or execute work dependent on an unanswered material decision; wait for the owner's answer. For a small bounded change needing only ordinary clarification, honor the answer and continue the appropriate normal workflow without a separate scope confirmation or creating a specification and plan solely because clarification was needed.

Work through decisions in dependency order. Ask only questions whose prerequisites are settled, normally 2–4 related questions per round, or fewer when appropriate. Wait for the owner's answers before the next round. For significant decisions, present realistic options, a recommendation, its rationale and trade-offs; invite the owner to accept, reject or modify it. Stop when material decisions are resolved, rather than exhausting hypothetical details; keep unresolved material decisions visible.

Distinguish owner-requested functionality, explicitly approved recommendations, necessary safeguards, deferred improvements, explicit exclusions and unresolved material decisions. An optional recommendation is not a requirement unless the owner explicitly accepts it. Require explicit acceptance of each optional recommendation, including any modification; a proposal, silence or a factual answer is not acceptance. Do not treat general scope confirmation as acceptance of an unaccepted proposal. A declined idea remains excluded from the specification, plan and implementation unless the owner later changes that decision. Recommend any later out-of-scope optional additions to the owner rather than silently adding them.

Classify excluded or declined ideas as excluded, not also deferred. Mark an idea deferred only when the owner intentionally leaves it for later; do not present a decline as accepted future work or propose it again unless the owner reopens it. Do not treat unrelated implementation details as owner decisions.

Explain essential, proportionate security, correctness and reliability safeguards as safeguards, not approved recommendations; do not relabel optional proposals as safeguards. For external API credentials, explain appropriate credential handling without inventing unrelated authentication or enterprise infrastructure. If an essential safeguard or material scope change is disputed or unresolved, explain it and seek the owner's decision. Do not repeatedly seek approval for ordinary implementation details or proportionate safeguards within confirmed scope.

Distinguish restrictions on the current testing or agent session from product requirements and features. Do not invent implementation or deferred features from execution restrictions. Preserve the owner's actual source requirements and leave source feasibility unresolved when it cannot be verified.

For specifications and handoffs, derive measurable functional outcomes from confirmed scope. Preserve owner-supplied or explicitly accepted metrics and proportionate safeguards. Do not present unapproved quantitative performance, capacity, workload or other targets as confirmed requirements merely to satisfy generic measurable-outcomes guidance, even as revisable assumptions. Keep material unsupported thresholds explicitly unresolved or recommend them for owner decision; retain latitude for ordinary implementation details.

## Scope confirmation before specification following discovery

Present a concise summary with these eight categories, noting none or unresolved where appropriate:

1. **Problem** (and rationale)
2. **Intended outcome**
3. **Core features** requested by the owner
4. **Approved recommendations**
5. **Constraints and safeguards**
6. **Explicit exclusions**
7. **Deferred features**
8. **Unresolved decisions**

Ask for explicit owner confirmation before generating a specification. Preserve each item's decision provenance in the summary, normal Spec Kit artifacts and Architect/Engineer handoffs. Carry the confirmed scope, decisions, safeguards and exclusions forward. Do not silently resolve unresolved material decisions. Scope confirmation permits specification work; it does not approve the specification, plan or implementation. The existing specification and plan approval gates remain distinct; the owner may approve both together.

## Provenance and license

Adapted from Matt Pocock's [mattpocock/skills](https://github.com/mattpocock/skills), revision `fe3b143d813e0d9f0b22531e4e4c5f239745d643`, `skills/productivity/grill-me/` and `skills/productivity/grilling/` (MIT). The upstream delegation and dependency-aware questioning, recommendations and shared-understanding confirmation are adapted to short, material-decision-focused rounds and explicit scope classifications, rather than exhaustive whole-frontier interviews.

MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
