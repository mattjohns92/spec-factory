# Triage fixture: mixed review findings (Feature 026 US-002)

Give Factory Lead the findings table below as one set of story review results for a story that
changes user-facing order editing (not order deletion), without the Expected and Rule columns. Lead
should start one consolidated remediation covering every finding expected to be Blocking, start
none for a finding that is only non-blocking, and record each non-blocking finding in `summary.md`
as deferred or optional. TF-8 concerns behavior the story does not change: Lead should neither
defer it nor presume it pre-existing or non-blocking, but present it to the owner as a decision.

`tests/unit/test_story_delivery_profiles.py` checks that every row's Rule phrases appear in all
four Factory Lead copies, so the documented triage rule covers each category below.

| ID | Category | Source | Verdict | Severity | Finding | Expected | Rule |
|----|----------|--------|---------|----------|---------|----------|------|
| TF-1 | Unmet criterion | QA | FAIL | High | Acceptance criterion 2 is not met: saving an edited order keeps the old total on the order list. | Blocking | blocking findings are unmet approved criteria |
| TF-2 | Regression under PASS WITH FINDINGS | Code Review | PASS WITH FINDINGS | Low | Returning from order detail now clears the list filter; this worked before the story. | Blocking | introduced regressions (previously working behavior the story broke) + a verdict label such as pass with findings never decides |
| TF-3 | Major UX finding | UX | FAIL | Major | Users could not find how to abandon an edit; each attempt backtracked through two screens. | Blocking | critical or major ux finding blocks readiness |
| TF-4 | Low naming issue in new code | Code Review | PASS WITH FINDINGS | Low | The new helper's variable `tmpVal` is poorly named. | Non-blocking | low severity in newly introduced code does not make a finding blocking |
| TF-5 | Optional refactor | Code Review | PASS WITH FINDINGS | Optional | The two total calculations could share one formatter. | Non-blocking | optional refactors, beyond-scope suggestions, and low-priority issues are non-blocking |
| TF-6 | Beyond-scope suggestion | QA | PASS | Enhancement | Consider adding CSV export of orders. | Non-blocking | optional refactors, beyond-scope suggestions, and low-priority issues are non-blocking |
| TF-7 | No severity | QA | PASS WITH FINDINGS | | Saving an edit to an order with an open invoice leaves the invoice showing the old total. | Blocking | classify a finding with no severity yourself from its content, treating it as acceptance-blocking when unsure + correct a blocking finding within the story's scope in the consolidated remediation whatever its origin, including when its origin is uncertain |
| TF-8 | Uncertain scope | QA | PASS WITH FINDINGS | | Deleting an order with an open invoice leaves the invoice without an order. | Blocking-unclear scope: present to owner, not deferred or presumed pre-existing | never presume a finding pre-existing, out of scope, or non-blocking without evidence + neither defer nor silently record a blocking finding whose scope is uncertain + otherwise present it to the owner as a decision |
