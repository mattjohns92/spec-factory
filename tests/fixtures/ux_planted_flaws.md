# Planted usability flaws in test-app/web.py

Do not give this file, or its contents, to a UX, QA, or code reviewer before their review is finished.
It is the answer key for checking what a blind review finds. The flaws are deliberate: do not fix them.

| ID | Flaw | Expected severity |
| --- | --- | --- |
| UX-01 | Editing a task is reachable only through the "Data index" footer link and a list of entity numbers. Neither the list nor the task's own page offers or mentions editing. | Critical |
| UX-02 | "Delete" sits beside "Mark done", looks identical, and acts at once with no confirmation or undo. | Major |
| UX-03 | A validation error discards what the user typed: the create form returns blank and the edit form returns the old values. The title limit is not stated beforehand. | Major |
| UX-04 | Saving an edit reloads the same form with no confirmation that anything was saved. | Minor |
| UX-05 | Implementation jargon: "Entity", "Persist", "ERR_VALIDATION", "varchar(40)", "Done: true". | Minor |
| UX-06 | Creating a task starts with a step that asks for a type but offers only one. | Minor |
| UX-07 | The same things have different names: task, item, and entity; Submit and Persist; OPEN/CLOSED and done/not done. | Minor |
| UX-08 | The notes box has no visible label or accessible name in either form. | Minor |

Severity is a judgment, so a review may reasonably differ by one level. A review that misses UX-01,
UX-02, or UX-03 has missed a critical or major flaw.
