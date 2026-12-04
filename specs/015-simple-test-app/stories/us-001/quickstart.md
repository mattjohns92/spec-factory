# Story Acceptance Guide: US1 - Use a small test app

**Objective:** Run the repository-local CLI, enter a task name, and see it displayed. The app does not persist tasks. This story has no earlier-story dependency.

## Prerequisites

- Work from the repository root.
- Python 3.11 or newer is available as `python`.
- No separate test copy or additional app configuration is required.

## Required data and configuration

Choose a task name containing at least one non-whitespace character, such as `Write a test`. No configuration or saved data is required.

## Exercise steps and expected results

1. Start the app:
   ```powershell
   python test-app\app.py
   ```
   **Expected:** The app prompts for a task.

2. Enter `Write a test` and press Enter.<br>
   **Expected:** The app displays `Write a test` as the task and does not report an input error.

3. Start the app again and enter `Second task`.<br>
   **Expected:** The app displays `Second task`; it does not restore or display `Write a test` from the previous run.

4. Confirm the app is being run from the repository's `test-app\app.py`.<br>
   **Expected:** The in-repository app is the target; no separate copy or workspace is needed.

## Negative and edge checks

- Enter only spaces and press Enter. **Expected:** The app reports an input error and does not report a successful task entry.
- Send end-of-input at the prompt (for example, press Ctrl+Z then Enter in Windows PowerShell). **Expected:** The app reports an input error and does not report a successful task entry.

## Later-story exclusions

This guide covers only US1's single task-entry/display flow. It does not cover task lists, completion tracking, storage, or separate test-project orchestration.

## Dependencies and limitations

There is no dependency on an earlier story. Passing these checks does **not** prove a live Spec Factory workflow; it only checks this app's behavior and its availability as a direct in-repository target.

The required outcomes are clear, but the spec does not prescribe exact error wording or an exit code for invalid input. Judge those cases by whether an error is communicated and no success is reported.
