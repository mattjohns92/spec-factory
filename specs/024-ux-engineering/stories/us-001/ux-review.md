# US-001 Rendered UX Review Record

**Date**: 2026-12-17 | **Subject**: `test-app/web.py`, a sample page flawed on purpose. Its FAIL is the expected result and does not block this story.

**Setup**: a fresh Claude Code 2.1.351 session running the `ux-designer` profile, with `@playwright/mcp` 0.0.87 (`--isolated --headless`) and installed Chrome. Its folder held only the profile, the review skill and the shared policy: no source, specification or answer key. The session had 21 tools, all on the profile's allow-list, made 130 tool calls and had no permission denials.

The report below is unedited.

---

# UX Review: to-do list app

**Verdict: FAIL.** One critical and three major findings are open. The critical one is that a first-time user has no reasonable way to find how to correct a task.

- **Role:** an office worker keeping a short personal to-do list, new to the app, on a laptop and sometimes a phone.
- **Independence:** I had no earlier involvement and saw no design, guidelines or source. I skipped those comparisons, so no guideline breaches are cited.
- **Browser tools:** Playwright navigate, back, snapshot, screenshot, click, type, press key, wait, resize and close.
- **Viewports:** 1280×720 (the default window, judged from the screenshots) and 375×667.
- **Task wording:** used as given, as none of the tasks named controls.

## Tasks and paths

| Task | Path | Result |
|---|---|---|
| 1. Record something with a note | Tasks → New item → "Standard item" → Next → form → Submit | Completed. There was a pointless step and an unlabelled note box. Submitting without a title erased the note. |
| 2. Correct an entry | Task page (no edit option) → footer "Data index" → "Entity 4" → Persist | Completed only by trying the last unexplored link. I would expect many real users to give up at the task page. |
| 3. Mark a job finished | Task → Mark done | Completed easily. "Mark not done" reverses it. |
| 4. Remove an entry | Task → Delete | Completed at once, with no confirmation, message or undo. |

I repeated all four tasks by keyboard at phone width, and all could be completed. Tab order was logical, and focus was visible wherever I captured it.

## Blocking findings

### 1. Critical: correcting a task is effectively hidden
- **Category:** observed defect
- **Goal and location:** Task 2; task page, Data index and "Entity N" page.
- **Observed:**
  - The task page offers only "Mark done" and "Delete".
  - The edit form is reached through a small footer link, "Data index". That page lists "Entity 1", "Entity 3" and so on, without task titles.
  - The only clue linking the two is the line "Entity 4" on the task page.
  - The save button is labelled "Persist". Saving reloads the same form with no confirmation.
- **Why it matters (inference):** nothing suggests that "Data index" is where you edit. Users would probably delete and re-create the task instead. Those who do find the form may open the wrong entry or be unsure it saved.
- **Evidence:** `/tasks/4`, `/entities` and `/entities/4`. I confirmed the save only by returning to the list.
- **Fix:** put an "Edit" action on the task page that opens the form under the task's name. Use "Save", then return to the task with a "Saved" message. Remove "Data index" and the "Entity N" text from the user interface.

### 2. Major: a missing title wipes what the user typed
- **Category:** observed defect
- **Goal and location:** Tasks 1 and 2; create and edit forms.
- **Observed:**
  - On create, I entered a note with no title and submitted. The form came back with the note gone.
  - On edit, I cleared the title and changed the note. Both fields went back to their old values, losing the new note.
  - Both forms showed "ERR_VALIDATION: title is null or empty" as plain text above the form. On edit, it appeared above a title field that was filled in again.
- **Why it matters:** a simple slip costs the user their work, and the message reads like a system fault. On edit, it contradicts what is on screen.
- **Fix:** keep all entered values. Show "Enter a title" beside the field, link it to the field for assistive technology, and move focus there. Mark the title as required.

### 3. Major: Delete is immediate and permanent
- **Category:** observed defect
- **Goal and location:** Task 4; task page.
- **Observed:**
  - One click or Enter deletes the task and returns to the list without a message.
  - Delete sits directly beside "Mark done", with the same size and colour.
  - I found no undo. Browser Back showed the deleted task as if it still existed, but pressing "Mark done" there gave "Not found".
- **Why it matters (inference):** a mis-tap is plausible, especially on a phone, and the task and its note are lost. The Back behaviour can suggest the task was recovered.
- **Fix:** preferably show "Task deleted" with Undo; otherwise ask for confirmation naming the task. Make Delete visually secondary and set it apart.

### 4. Major: the note box has no label
- **Category:** observed defect
- **Goal and location:** Tasks 1 and 2; create and edit forms.
- **Observed:** the second box has no visible label, and the accessibility snapshot shows no name for it. "Title" is labelled correctly.
- **Why it matters (inference):** sighted users must guess its purpose. Screen reader users would probably hear only an unnamed text field.
- **Fix:** add a visible, associated label such as "Notes (optional)".

## Non-blocking findings

**5. Minor: creating a task has a step with no choice** (observed defect)
- "Create item" first shows one preselected option, "Standard item", and a Next button. This adds a page to the most frequent task and suggests a decision that does not exist.
- **Fix:** open the form directly from the list.

**6. Minor: wording is inconsistent and technical** (observed defect)
- The same thing is called "Task", "item" and "Entity". Its status is "OPEN/CLOSED" in the list but "Done: true/false" on the task page, while the button says "Mark done".
- **Fix:** use "task" throughout, "To do" and "Done" for status, and "Add task" for both the link and the save button.

**7. Minor: the main action is easy to overlook** (observed defect)
- "New item" is a plain link below the table, so it moves further down as the list grows.
- **Fix:** make it an "Add task" button above the list.

**8. Minor: form fields are wider than the page content** (observed defect)
- Both fields extend past the content column at both sizes. At 375 px the title field reaches or passes the screen's right edge, and one screenshot showed the page shifted slightly sideways.
- **Fix:** keep fields within the column width.

**9. Minor: leaving an edit discards it silently** (observed defect)
- I changed a note and followed the "Tasks" link. The change was lost without warning, and neither form has a Cancel action.
- **Fix:** add Cancel, and warn when there are unsaved changes.

**10. Enhancement: finish a task from the list** (optional improvement)
- Marking a task done means opening it first. A labelled checkbox on each row would shorten a frequent action.

## Existing problems unrelated to the story
None identified. I had no baseline to separate older problems from new ones.

## Unverified
- Actual screen reader output; I inspected only the accessibility snapshot.
- A real phone, touch input, the on-screen keyboard, browser zoom, and browsers other than the one supplied.
- Measured colour contrast and touch target sizes.
- Long titles or notes, a long list, and an empty list.
- Leaving the create form part-way; I tested this only on the edit form.

## Test data left behind
"Book meeting room" is deleted. "Call Priya about Q1 figures" was added and marked done. My other test task was created and deleted.

## Re-review
After fixes, repeat Tasks 1, 2 and 4, including the missing-title and accidental-delete cases, at both sizes and by keyboard. Repeat Task 3 if the status wording or list actions change.
