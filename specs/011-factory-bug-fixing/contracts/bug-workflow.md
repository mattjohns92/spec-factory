# Contract: Owner-Facing Bug Workflow

## Entry and assessment

- The owner can describe a bug to Factory Lead in ordinary language and need not invoke bug commands or manage handoffs.
- Lead asks only for essential missing evidence and sends Engineer the report and relevant context for the official assessment process.
- Lead identifies risk and gets explicit approval before consequential high-risk, destructive or materially ambiguous changes.
- Missing extension, unavailable skills, denied permissions and unreproduced symptoms are reported honestly, with actionable next steps.

## Correction, QA and review

- Engineer applies the assessed correction using the official fix process, within requested scope.
- QA remains read-only, executes verification using the official test procedure and returns actual verdict, findings, commands, results and limitations. Lead writes the official-format verification artifact faithfully and identifies the adaptation and report writer.
- The original reproduction is exercised when available. If it is not exercised, a verified verdict is not permitted.
- Code Reviewer separately reviews the actual change against the requirements and evidence. A subsequent relevant change requires affected verification and focused re-review.

## Retries and output

- After a QA or review defect, Lead coordinates bounded Engineer → QA → Code Reviewer corrections. Use fresh, linked attempt artifacts where supported; never silently overwrite previous reports or use stale evidence.
- The owner may configure the correction-attempt limit; the default is two attempts after the initial failure. Escalate when exhausted, unsafe or materially out of scope. An unavoidable report overwrite requires an explanation and approval for that specific operation.
- Report final status, changed files, actual tests and results, review, artifact locations, limitations, outstanding decisions and actual model observations when available. Unknown is not success.

## Compatibility constraint

The linked-slug retry and Lead-written report are adaptations to be validated against the installed upstream extension and delegated runtime; do not represent them as upstream-proven capabilities merely from this contract.
