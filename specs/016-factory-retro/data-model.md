# Data Model: Factory Retrospective Skill

The feature introduces no persistent application data model, database, or telemetry store. The following are conceptual report elements used to validate the human-readable output.

## Retrospective Report

Represents one review of a development session or feature.

| Field | Meaning | Validation |
|---|---|---|
| Source project | Project/repository identity, if available | Do not guess missing identity |
| Reviewed session or feature | Session, feature, or work identity, if available | State when not identifiable |
| Review scope | Evidence sources and activity areas actually reviewed | Must not claim uninspected sources |
| Evidence limitations | Unavailable, omitted, or incomplete evidence | Describe the effect on findings |
| Executive summary | Concise overview of supported findings and positives | Must not overstate the evidence |
| Findings | Prioritized list of evidence-backed observations | Each finding follows the fields below |
| Positive observations | Practices supported by evidence and worth preserving | Distinguish observed practice from recommendation |
| Handoff guidance | How a Factory Lead can investigate the report | Must state report is not implementation authorization |

## Finding

Represents one potential improvement or positive execution observation.

| Field | Meaning | Validation |
|---|---|---|
| Classification | Application-specific, potential Factory-wide, or other relevant category | Do not generalize without evidence |
| Observed behavior | What happened, stated as observation | Keep separate from explanation |
| Evidence and provenance | Relevant self-contained excerpt or faithful summary, with source context | References alone are insufficient; omit or qualify unavailable evidence |
| Potential impact | Possible effect on quality, reliability, or efficiency | Identify as impact, not measured fact unless measured |
| Suspected cause | Possible explanation, if evidence supports a useful hypothesis | Label as hypothesis; otherwise say unknown |
| Recommendation | Investigation or possible improvement | Suggestion only; does not authorize changes |
| Priority | Relative order/importance | Explain basis in context; do not imply unsupported numeric scale |
| Confidence | Confidence that the observation is accurately supported | Explain uncertainty or evidence limitations |
| Verification suggestion | Observable way to assess an eventual improvement | Must not trade quality or reliability for speed |

## Evidence Item

Represents session or project information actually visible to and inspected by the skill.

| Field | Meaning | Validation |
|---|---|---|
| Source | Visible conversation activity or inspected project artifact | Do not claim hidden or unavailable source access |
| Context | Enough surrounding information to interpret the evidence | Include enough for a reader without source access |
| Representation | Safe excerpt or faithful summary included in the report | Redact sensitive details; disclose material omissions |
| Limitation | Missing context, unavailable source, or uncertainty | State the impact; do not fill gaps by inference |
