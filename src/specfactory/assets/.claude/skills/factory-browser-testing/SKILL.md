---
name: factory-browser-testing
description: Guidance for reliable, targeted Playwright browser tests that do not overload the machine. Use when adding, changing or debugging browser or end-to-end tests. Do not use for unit tests or for a UX review.
---

# Browser Testing

Test a journey in the browser only when a cheaper unit, component or integration test cannot prove it.
Use the project's existing Playwright configuration, fixtures and helpers.

## Writing tests

- Cover the story's main journey and the failure most likely to hurt a user. Test one behavior per
  test, named for that behavior.
- Find elements by role and accessible name, then label or text. Use a test identifier only when there
  is no user-visible handle, and avoid CSS paths.
- Use assertions that wait, such as `await expect(locator).toBeVisible()`. Never use a fixed delay.
  Wait for the visible result, not for `networkidle`.
- Start listening for a response, download or popup before the action that causes it.
- Assert the outcome that matters, for example that saved data survives a reload, not only that a
  message appeared.

## Isolation

- Each test creates its own data and passes alone, in any order and beside other tests. Use unique
  names rather than cleaning shared records.
- Set up state through the API or a fixture and use the interface only for what is being tested.
- Use a test database and test accounts. Never point tests at production.
- Replace external services at the network edge. Do not replace the part whose integration the test
  is meant to prove.
- Control the clock and random values when the result depends on them.

## Running them without wasting time

- While working, run one file or one test by name in one browser project. Check that the filter
  matched the tests you intended.
- Run one browser suite at a time and keep the project's worker limit. Too many workers on a busy
  machine cause timeouts that look like product defects.
- Reuse a running development server where the configuration allows, and stop only servers and
  browsers you started.

## When a test fails

- Read the error, then the trace or screenshot, before changing anything. Decide whether the product,
  the test, its data or the environment is wrong.
- Fix the cause. Do not raise timeouts, add retries, skip the test or weaken the assertion to make it
  pass.
- If it passes on a rerun, treat it as flaky and look for a race, shared data or a missing wait.
